import { afterEach, describe, expect, test, vi } from "vitest";

import { HttpPiInteractionClient } from "../src/projectkoios/references/console/pi-interaction.js";

const bindingId = `reference-document-binding:sha256:${"a".repeat(64)}`;

afterEach(() => vi.unstubAllGlobals());

describe("HTTP Pi interaction client", () => {
  test("decodes the configured model policy", async () => {
    const fetch = vi.fn().mockResolvedValue(new Response(JSON.stringify({
      available: true,
      model_label: "approved-local/model",
      private_source_text_allowed: true,
    })));
    vi.stubGlobal("fetch", fetch);

    const configuration = await new HttpPiInteractionClient().loadConfiguration(new AbortController().signal);

    expect(configuration).toEqual({
      available: true,
      modelLabel: "approved-local/model",
      privateSourceTextAllowed: true,
    });
    expect(fetch).toHaveBeenCalledWith("/api/pi", expect.objectContaining({ cache: "no-store" }));
  });

  test("sends only the bounded selected-passage projection", async () => {
    const fetch = vi.fn().mockResolvedValue(new Response(JSON.stringify({
      request_id: "pi-request:fixture-1",
      state: "accepted",
    })));
    vi.stubGlobal("fetch", fetch);

    const accepted = await new HttpPiInteractionClient().submit({
      question: "Start permitted processing for this binding.",
      selectedPassage: {
        bindingId,
        sourceRevision: "semantic-transcript:revision:7",
        passage: "Exact selected passage.",
      },
      sharePrivateSourceText: true,
    });

    expect(accepted).toEqual({ requestId: "pi-request:fixture-1", state: "accepted" });
    const init = fetch.mock.calls[0]?.[1] as RequestInit;
    if (typeof init.body !== "string") throw new Error("Expected JSON request body");
    expect(JSON.parse(init.body)).toEqual({
      binding_id: bindingId,
      source_revision: "semantic-transcript:revision:7",
      passage: "Exact selected passage.",
      question: "Start permitted processing for this binding.",
      share_private_source_text: true,
    });
  });

  test("loads only the matching bounded assistant response", async () => {
    const fetch = vi.fn().mockResolvedValue(new Response(JSON.stringify({
      request_id: "pi-request:fixture-1",
      state: "complete",
      response: "Synthetic bounded assistant response.",
    })));
    vi.stubGlobal("fetch", fetch);

    const status = await new HttpPiInteractionClient().loadStatus(
      "pi-request:fixture-1",
      new AbortController().signal,
    );

    expect(status).toEqual({
      requestId: "pi-request:fixture-1",
      state: "complete",
      response: "Synthetic bounded assistant response.",
    });
    expect(fetch).toHaveBeenCalledWith(
      "/api/pi/requests/pi-request%3Afixture-1",
      expect.objectContaining({ cache: "no-store" }),
    );
  });

  test("rejects text that cannot round-trip as exact UTF-8", async () => {
    const fetch = vi.fn();
    vi.stubGlobal("fetch", fetch);

    await expect(new HttpPiInteractionClient().submit({
      question: "Explain this passage.",
      selectedPassage: {
        bindingId,
        sourceRevision: "private-\ud800-value",
        passage: "Selected text.",
      },
      sharePrivateSourceText: true,
    })).rejects.toThrow("Invalid Pi interaction request");
    expect(fetch).not.toHaveBeenCalled();
  });

  test("rejects malformed acceptance records", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response(JSON.stringify({
      request_id: "/private/session/path",
      state: "accepted",
    }))));

    await expect(new HttpPiInteractionClient().submit({
      question: "Explain this passage.",
      selectedPassage: {
        bindingId,
        sourceRevision: "revision-1",
        passage: "Selected text.",
      },
      sharePrivateSourceText: true,
    })).rejects.toThrow("Invalid Pi acceptance response");
  });
});
