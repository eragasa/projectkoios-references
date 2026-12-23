import { readFileSync } from "node:fs";

import { describe, expect, it, vi } from "vitest";

import {
  HttpBibliographyProcessor,
  type BibliographyProcessingRequest,
  type BibliographyProcessingResult,
} from "../src/projectkoios/references/console/bibliography-processing.js";

const bibliographyText = `@article{Lowdin1950,
  author = {Per-Olov Löwdin},
  title = {On the Non-Orthogonality Problem},
  year = {1950},
  doi = {10.1063/1.1747632}
}
`;
const request: BibliographyProcessingRequest = {
  repository_id: "ksdft2effmass",
  source_path: "references.bib",
  source_revision: "\ufeffmain\u007f",
  bibliography_text: bibliographyText,
};
const goldenWire = readFileSync(
  new URL("./fixtures/bibliography-processing-result.json", import.meta.url),
  "utf-8",
);
const goldenResult = JSON.parse(goldenWire) as BibliographyProcessingResult;

function processorFor(value: unknown): HttpBibliographyProcessor {
  return new HttpBibliographyProcessor({
    fetch: vi.fn<typeof globalThis.fetch>().mockResolvedValue(
      new Response(JSON.stringify(value), {
        status: 200,
        headers: { "content-type": "application/json" },
      }),
    ),
  });
}

describe("HttpBibliographyProcessor", () => {
  it("posts the request and accepts Python-produced canonical identities", async () => {
    const fetch = vi.fn<typeof globalThis.fetch>().mockResolvedValue(
      new Response(goldenWire, {
        status: 200,
        headers: { "content-type": "application/json" },
      }),
    );
    const processor = new HttpBibliographyProcessor({
      endpoint: "http://127.0.0.1:51356/api/bibliographies/process",
      fetch,
    });

    const observed = await processor.process(request);

    expect(observed).toEqual(goldenResult);
    expect(fetch).toHaveBeenCalledOnce();
    const [, options] = fetch.mock.calls[0] ?? [];
    expect(options?.method).toBe("POST");
    const body = options?.body;
    if (typeof body !== "string") {
      throw new TypeError("request body must be text");
    }
    expect(JSON.parse(body)).toEqual({
      repository_id: request.repository_id,
      source_path: request.source_path,
      source_revision: request.source_revision,
      bibliography_base64: Buffer.from(
        request.bibliography_text,
        "utf-8",
      ).toString("base64"),
    });
  });

  it("rejects extra fields outside the core result contract", async () => {
    await expect(
      processorFor({ ...goldenResult, accepted: true }).process(request),
    ).rejects.toThrow("invalid result");
  });

  it("rejects malformed successful responses", async () => {
    await expect(
      processorFor({ contract_id: "wrong" }).process(request),
    ).rejects.toThrow("invalid result");
  });

  it("rejects an empty entry tuple that Python cannot construct", async () => {
    const empty = JSON.parse(goldenWire) as {
      entries: { items: unknown[] };
    };
    empty.entries.items = [];

    await expect(processorFor(empty).process(request)).rejects.toThrow(
      "invalid result",
    );
  });

  it("rejects a response correlated to different source content", async () => {
    await expect(
      processorFor(goldenResult).process({
        ...request,
        bibliography_text: `${bibliographyText}\n`,
      }),
    ).rejects.toThrow("invalid result");
  });

  it("rejects a fabricated result identity", async () => {
    const tampered = {
      ...goldenResult,
      result_id: `bibliography-processing-result:sha256:${"0".repeat(64)}`,
    };

    await expect(processorFor(tampered).process(request)).rejects.toThrow(
      "invalid result",
    );
  });

  it("rejects terminal newlines in Python-fullmatch fields", async () => {
    const badRequestId = {
      ...goldenResult,
      request_id: `${goldenResult.request_id}\n`,
    };
    const badCitekey = JSON.parse(goldenWire) as {
      entries: { items: Array<{ citekey: string }> };
    };
    const first = badCitekey.entries.items[0];
    if (first === undefined) {
      throw new Error("golden fixture requires one entry");
    }
    first.citekey = `${first.citekey}\n`;

    await expect(processorFor(badRequestId).process(request)).rejects.toThrow(
      "invalid result",
    );
    await expect(processorFor(badCitekey).process(request)).rejects.toThrow(
      "invalid result",
    );
  });

  it("rejects a validly shaped request identity from another request", async () => {
    const tampered = {
      ...goldenResult,
      request_id: `bibliography-processing-request:sha256:${"0".repeat(64)}`,
    };

    await expect(processorFor(tampered).process(request)).rejects.toThrow(
      "invalid result",
    );
  });

  it("rejects non-UTF-8 request metadata before transport", async () => {
    const fetch = vi.fn<typeof globalThis.fetch>();
    const processor = new HttpBibliographyProcessor({ fetch });

    await expect(
      processor.process({ ...request, source_revision: "\ud800" }),
    ).rejects.toThrow("request is invalid");
    expect(fetch).not.toHaveBeenCalled();
  });

  it("reports sanitized HTTP failure status", async () => {
    const processor = new HttpBibliographyProcessor({
      fetch: vi.fn<typeof globalThis.fetch>().mockResolvedValue(
        new Response('{"detail":"private source text"}', { status: 422 }),
      ),
    });

    await expect(
      processor.process({
        repository_id: "physkit",
        source_path: "references.bib",
        bibliography_text: "invalid",
      }),
    ).rejects.toThrow("Bibliography processing failed (422)");
  });
});
