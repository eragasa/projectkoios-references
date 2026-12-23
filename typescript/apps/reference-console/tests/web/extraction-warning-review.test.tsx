import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { ExtractionWarningReviewWorkspace } from "@projectkoios/references-workspace/console/ExtractionWarningReviewWorkspace";
import type { ExtractionWarningReviewProposal } from "@projectkoios/references-workspace/console/extraction-warning-review";

const digest = "a".repeat(64);
const queue = {
  queue_id: `private-reference-extraction-warning-review-queue:sha256:${"b".repeat(64)}`,
  record_kind: "private-reference-extraction-warning-review-queue",
  source_blob_id: `blob:sha256:${digest}`,
  publication_id: `page-projection-publication:sha256:${"c".repeat(64)}`,
  extraction_manifest_id: `manifest:sha256:${"d".repeat(64)}`,
  warning_count: 2,
  warning_code_counts: {
    "pdf.invalid_block_geometry": 1,
    "pdf.low_text_density": 1,
  },
  invalid_geometry_reason_counts: {
    negative_coordinate: 0,
    outside_page: 1,
  },
  pages_with_warnings: 2,
  low_text_density_page_count: 1,
  invalid_geometry_page_count: 1,
  maximum_warnings_on_one_page: 1,
  records: [
    {
      warning_id: `warning:sha256:${"e".repeat(64)}`,
      code: "pdf.invalid_block_geometry",
      severity: "warning",
      page_index: 0,
      source_object_ids: ["page:0:block:0"],
      geometry_reason: "outside_page",
      character_count: null,
      review_disposition: "unreviewed",
      suggested_recovery: "bounded-rendered-page-review",
    },
    {
      warning_id: `warning:sha256:${"f".repeat(64)}`,
      code: "pdf.low_text_density",
      severity: "warning",
      page_index: 1,
      source_object_ids: [],
      geometry_reason: null,
      character_count: 10,
      review_disposition: "unreviewed",
      suggested_recovery: "bounded-ocr-review",
    },
  ],
  authority: "references-review-queue-only",
  limitations: ["automated-warning-inventory"],
};

function queueFile() {
  return new File([JSON.stringify(queue)], "queue.json", {
    type: "application/json",
  });
}

beforeEach(() => {
  Object.defineProperty(URL, "createObjectURL", {
    configurable: true,
    value: vi.fn(() => "blob:review-pdf"),
  });
  Object.defineProperty(URL, "revokeObjectURL", {
    configurable: true,
    value: vi.fn(),
  });
});

describe("ExtractionWarningReviewWorkspace", () => {
  it("verifies the exact local PDF and opens the selected warning page", async () => {
    const user = userEvent.setup();
    render(
      <ExtractionWarningReviewWorkspace
        digestPdf={vi.fn(() => Promise.resolve(digest))}
      />,
    );

    await user.upload(screen.getByLabelText("Warning review queue"), queueFile());
    expect(await screen.findByText("Total warnings")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Review page 2" })).toBeVisible();

    await user.upload(
      screen.getByLabelText("Exact PDF"),
      new File(["%PDF-test"], "source.pdf", { type: "application/pdf" }),
    );

    expect(await screen.findByText("Exact bytes verified")).toBeInTheDocument();
    const frame = screen.getByTitle("Exact PDF page 2");
    expect(frame).toHaveAttribute("src", "blob:review-pdf#page=2&zoom=page-width");
  });

  it("rejects PDF bytes that differ from the queue source", async () => {
    const user = userEvent.setup();
    render(
      <ExtractionWarningReviewWorkspace
        digestPdf={vi.fn(() => Promise.resolve("0".repeat(64)))}
      />,
    );
    await user.upload(screen.getByLabelText("Warning review queue"), queueFile());
    await screen.findByText("Total warnings");

    await user.upload(
      screen.getByLabelText("Exact PDF"),
      new File(["%PDF-other"], "other.pdf", { type: "application/pdf" }),
    );

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Selected PDF does not match",
    );
    expect(screen.queryByTitle(/Exact PDF page/u)).not.toBeInTheDocument();
  });

  it("bulk-dispositions one warning type only after an explicit action", async () => {
    const user = userEvent.setup();
    render(
      <ExtractionWarningReviewWorkspace
        digestPdf={vi.fn(() => Promise.resolve(digest))}
      />,
    );
    await user.upload(screen.getByLabelText("Warning review queue"), queueFile());
    await screen.findByText("Total warnings");

    await user.selectOptions(
      screen.getByLabelText("Warning type"),
      "pdf.invalid_block_geometry",
    );
    await user.selectOptions(
      screen.getByLabelText("Bulk review disposition"),
      "no-action-content-readable",
    );
    await user.type(
      screen.getByLabelText("Shared private review note"),
      "Representative pages readable",
    );
    await user.click(
      screen.getByRole("button", { name: "Apply to 1 filtered warnings" }),
    );

    expect(await screen.findByRole("status")).toHaveTextContent(
      "Applied no-action-content-readable to 1 filtered warnings",
    );
    expect(screen.getByLabelText("Review disposition")).toHaveValue(
      "no-action-content-readable",
    );
  });

  it("exports only explicit operator review proposals", async () => {
    const user = userEvent.setup();
    const exported = vi.fn<(value: ExtractionWarningReviewProposal) => void>();
    render(
      <ExtractionWarningReviewWorkspace
        digestPdf={vi.fn(() => Promise.resolve(digest))}
        onExport={exported}
      />,
    );
    await user.upload(screen.getByLabelText("Warning review queue"), queueFile());
    await screen.findByText("Total warnings");

    await user.selectOptions(
      screen.getByLabelText("Review disposition"),
      "intentional-low-text-page",
    );
    await user.type(screen.getByLabelText("Private review note"), "Blank divider");
    await user.type(screen.getByLabelText("Reviewer identifier"), "operator-local");
    await user.click(
      screen.getByRole("button", { name: "Export reviewed dispositions" }),
    );

    await waitFor(() => expect(exported).toHaveBeenCalledOnce());
    expect(exported.mock.calls[0]?.[0]).toEqual(
      expect.objectContaining({
        authority: "operator-proposal-not-applied",
        reviewer_id: "operator-local",
        decisions: [
          expect.objectContaining({
            page_index: 1,
            disposition: "intentional-low-text-page",
            note: "Blank divider",
          }),
        ],
      }),
    );
  });
});
