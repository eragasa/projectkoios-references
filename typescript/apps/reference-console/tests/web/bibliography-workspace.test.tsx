import { fireEvent, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { BibliographyWorkspace } from "@projectkoios/references-workspace/console/BibliographyWorkspace";
import type {
  BibliographyProcessingResult,
  BibliographyProcessor,
} from "@projectkoios/references-workspace/console/bibliography-processing";

const result: BibliographyProcessingResult = {
  schema_version: 1,
  contract_id: "projectkoios.references.bibliography-processing",
  contract_version: "0.1.0",
  request_id: `bibliography-processing-request:sha256:${"a".repeat(64)}`,
  result_id: `bibliography-processing-result:sha256:${"b".repeat(64)}`,
  repository_id: "projectkoios-formal",
  source_path: "bibliography/references.bib",
  source_revision: "main",
  bibliography_sha256: "c".repeat(64),
  bibliography_byte_size: 100,
  parser_identity: "projectkoios.integration.pybtex@1",
  effective_limits_id: `reference-io-limits:sha256:${"d".repeat(64)}`,
  diagnostics: {
    __projectkoios_type__: "tuple",
    items: [],
  },
  entries: {
    __projectkoios_type__: "tuple",
    items: [
      {
        entry_index: 0,
        citekey: "Lowdin1950",
        entry_type: "article",
        title: "On the Non-Orthogonality Problem",
        authors: {
          __projectkoios_type__: "tuple",
          items: ["Per-Olov Löwdin"],
        },
        year: "1950",
        doi: "10.1063/1.1747632",
        observation_id: `bibliography-observation:sha256:${"e".repeat(64)}`,
        candidate_id: `reference-candidate:sha256:${"f".repeat(64)}`,
        status: "proposed-noncanonical",
      },
    ],
  },
};

describe("BibliographyWorkspace", () => {
  it("processes content through the injected component and renders candidates", async () => {
    const process = vi.fn<BibliographyProcessor["process"]>().mockResolvedValue(
      result,
    );
    const user = userEvent.setup();
    render(<BibliographyWorkspace processor={{ process }} />);

    await user.type(screen.getByLabelText("Repository"), "projectkoios-formal");
    await user.type(screen.getByLabelText("Source revision"), "main");
    fireEvent.change(screen.getByLabelText("Bibliography content"), {
      target: { value: "@article{Lowdin1950}" },
    });
    await user.click(
      screen.getByRole("button", { name: "Process bibliography" }),
    );

    expect(process).toHaveBeenCalledWith({
      repository_id: "projectkoios-formal",
      source_path: "bibliography/references.bib",
      source_revision: "main",
      bibliography_text: "@article{Lowdin1950}",
    });
    expect(await screen.findByText("Lowdin1950")).toBeInTheDocument();
    expect(screen.getByText("10.1063/1.1747632")).toBeInTheDocument();
    expect(screen.getByText("proposed-noncanonical")).toBeInTheDocument();
  });

  it("preserves the repository-relative path when reading an exact UTF-8 file", async () => {
    const process = vi.fn<BibliographyProcessor["process"]>().mockResolvedValue(
      result,
    );
    const user = userEvent.setup();
    render(<BibliographyWorkspace processor={{ process }} />);

    await user.type(screen.getByLabelText("Repository"), "projectkoios-formal");
    await user.upload(
      screen.getByLabelText("Bibliography file"),
      new File(["@article{Lowdin1950}"], "references.bib", {
        type: "text/plain",
      }),
    );
    expect(screen.getByLabelText("Source path")).toHaveValue(
      "bibliography/references.bib",
    );
    expect(
      await screen.findByDisplayValue("@article{Lowdin1950}"),
    ).toBeInTheDocument();

    await user.click(
      screen.getByRole("button", { name: "Process bibliography" }),
    );
    expect(process).toHaveBeenCalledWith(
      expect.objectContaining({
        source_path: "bibliography/references.bib",
        bibliography_text: "@article{Lowdin1950}",
      }),
    );
  });

  it("ignores an older file read that completes after a newer selection", async () => {
    const user = userEvent.setup();
    render(
      <BibliographyWorkspace
        processor={{ process: vi.fn<BibliographyProcessor["process"]>() }}
      />,
    );
    let resolveFirst: ((value: ArrayBuffer) => void) | undefined;
    let resolveSecond: ((value: ArrayBuffer) => void) | undefined;
    const firstRead = new Promise<ArrayBuffer>((resolve) => {
      resolveFirst = resolve;
    });
    const secondRead = new Promise<ArrayBuffer>((resolve) => {
      resolveSecond = resolve;
    });
    const first = new File(["first"], "first.bib");
    const second = new File(["second"], "second.bib");
    Object.defineProperty(first, "arrayBuffer", { value: () => firstRead });
    Object.defineProperty(second, "arrayBuffer", { value: () => secondRead });

    await user.upload(screen.getByLabelText("Bibliography file"), first);
    await user.upload(screen.getByLabelText("Bibliography file"), second);
    resolveSecond?.(new TextEncoder().encode("second").buffer);
    expect(
      await screen.findByDisplayValue("second"),
    ).toBeInTheDocument();
    resolveFirst?.(new TextEncoder().encode("first").buffer);

    expect(screen.getByLabelText("Bibliography content")).toHaveValue(
      "second",
    );
  });

  it("rejects selected file bytes that cannot round-trip as UTF-8", async () => {
    const user = userEvent.setup();
    render(
      <BibliographyWorkspace
        processor={{ process: vi.fn<BibliographyProcessor["process"]>() }}
      />,
    );

    await user.upload(
      screen.getByLabelText("Bibliography file"),
      new File([new Uint8Array([0xff])], "invalid.bib"),
    );

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Bibliography file must be exact UTF-8 text",
    );
    expect(screen.getByLabelText("Bibliography content")).toHaveValue("");
  });

  it("clears a previous result when source fields change", async () => {
    const user = userEvent.setup();
    render(
      <BibliographyWorkspace
        processor={{
          process: vi
            .fn<BibliographyProcessor["process"]>()
            .mockResolvedValue(result),
        }}
      />,
    );
    await user.type(screen.getByLabelText("Repository"), "projectkoios-formal");
    await user.type(
      screen.getByLabelText("Bibliography content"),
      "@article{Lowdin1950}",
    );
    await user.click(
      screen.getByRole("button", { name: "Process bibliography" }),
    );
    expect(await screen.findByText("Lowdin1950")).toBeInTheDocument();

    await user.type(screen.getByLabelText("Bibliography content"), " ");

    expect(screen.queryByText("Lowdin1950")).not.toBeInTheDocument();
  });

  it("shows transport failures without exposing a result table", async () => {
    const user = userEvent.setup();
    render(
      <BibliographyWorkspace
        processor={{
          process: vi
            .fn<BibliographyProcessor["process"]>()
            .mockRejectedValue(new Error("Bibliography processing failed (503)")),
        }}
      />,
    );

    await user.type(screen.getByLabelText("Repository"), "physkit");
    await user.type(
      screen.getByLabelText("Bibliography content"),
      "@book{Ohring}",
    );
    await user.click(
      screen.getByRole("button", { name: "Process bibliography" }),
    );

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Bibliography processing failed (503)",
    );
    expect(
      screen.queryByText("Observed bibliography candidates"),
    ).not.toBeInTheDocument();
  });
});
