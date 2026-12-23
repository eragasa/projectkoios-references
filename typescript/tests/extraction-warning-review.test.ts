import { describe, expect, it } from "vitest";

import {
  parseExtractionWarningReviewQueue,
  verifyReviewPdf,
} from "../src/projectkoios/references/console/extraction-warning-review.js";

const digest = "a".repeat(64);

function queue() {
  return {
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
}

describe("extraction warning review queue", () => {
  it("validates bounded warning records and declared counts", () => {
    const parsed = parseExtractionWarningReviewQueue(queue());

    expect(parsed.warning_count).toBe(2);
    expect(parsed.records[1]?.page_index).toBe(1);
    expect(parsed.warning_code_counts["pdf.low_text_density"]).toBe(1);
  });

  it("rejects a queue whose counts differ from its records", () => {
    const value = queue();
    value.warning_count = 3;

    expect(() => parseExtractionWarningReviewQueue(value)).toThrow(
      "count differs",
    );
  });

  it("verifies exact PDF bytes against the queue digest", async () => {
    const file = new File(["%PDF-test"], "source.pdf", {
      type: "application/pdf",
    });

    await expect(
      verifyReviewPdf(file, `blob:sha256:${digest}`, () =>
        Promise.resolve(digest),
      ),
    ).resolves.toBeUndefined();
    await expect(
      verifyReviewPdf(file, `blob:sha256:${digest}`, () =>
        Promise.resolve("0".repeat(64)),
      ),
    ).rejects.toThrow("does not match");
  });
});
