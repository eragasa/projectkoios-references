export const EXTRACTION_WARNING_QUEUE_MAX_BYTES = 5_000_000;
export const EXTRACTION_WARNING_QUEUE_MAX_RECORDS = 10_000;
export const REVIEW_PDF_MAX_BYTES = 100_000_000;

export type ExtractionWarningCode =
  | "pdf.invalid_block_geometry"
  | "pdf.low_text_density";

export type WarningReviewDisposition =
  | "unreviewed"
  | "no-action-content-readable"
  | "rendered-page-review-required"
  | "bounded-ocr-required"
  | "intentional-low-text-page";

export interface ExtractionWarningReviewRecord {
  readonly warning_id: string;
  readonly code: ExtractionWarningCode;
  readonly severity: "warning";
  readonly page_index: number;
  readonly source_object_ids: readonly string[];
  readonly geometry_reason: string | null;
  readonly character_count: number | null;
  readonly review_disposition: "unreviewed";
  readonly suggested_recovery:
    | "bounded-rendered-page-review"
    | "bounded-ocr-review";
}

export interface ExtractionWarningReviewQueue {
  readonly queue_id: string;
  readonly record_kind: "private-reference-extraction-warning-review-queue";
  readonly source_blob_id: string;
  readonly publication_id: string;
  readonly extraction_manifest_id: string;
  readonly warning_count: number;
  readonly warning_code_counts: Readonly<Record<ExtractionWarningCode, number>>;
  readonly invalid_geometry_reason_counts: Readonly<
    Record<"negative_coordinate" | "outside_page", number>
  >;
  readonly pages_with_warnings: number;
  readonly low_text_density_page_count: number;
  readonly invalid_geometry_page_count: number;
  readonly maximum_warnings_on_one_page: number;
  readonly records: readonly ExtractionWarningReviewRecord[];
  readonly authority: "references-review-queue-only";
  readonly limitations: readonly string[];
}

export interface WarningReviewDecision {
  readonly warning_id: string;
  readonly page_index: number;
  readonly disposition: Exclude<WarningReviewDisposition, "unreviewed">;
  readonly note: string | null;
}

export interface ExtractionWarningReviewProposal {
  readonly record_kind: "private-reference-extraction-warning-review-proposal";
  readonly queue_id: string;
  readonly source_blob_id: string;
  readonly reviewer_id: string;
  readonly authority: "operator-proposal-not-applied";
  readonly decisions: readonly WarningReviewDecision[];
}

const QUEUE_ID =
  /^private-reference-extraction-warning-review-queue:sha256:[0-9a-f]{64}$/u;
const BLOB_ID = /^blob:sha256:[0-9a-f]{64}$/u;
const PUBLICATION_ID = /^page-projection-publication:sha256:[0-9a-f]{64}$/u;
const MANIFEST_ID = /^manifest:sha256:[0-9a-f]{64}$/u;
const WARNING_ID = /^warning:sha256:[0-9a-f]{64}$/u;

export function parseExtractionWarningReviewQueue(
  value: unknown,
): ExtractionWarningReviewQueue {
  const queue = object(value, "warning review queue");
  const recordsValue = array(queue.records, "warning review records");
  if (recordsValue.length > EXTRACTION_WARNING_QUEUE_MAX_RECORDS) {
    throw new Error("Warning review queue exceeds its record limit");
  }
  const records = recordsValue.map(parseRecord);
  const warningCount = integer(queue.warning_count, "warning_count");
  if (warningCount !== records.length) {
    throw new Error("Warning review queue count differs from its records");
  }
  const counts = object(queue.warning_code_counts, "warning_code_counts");
  const invalidGeometryCount = integer(
    counts["pdf.invalid_block_geometry"],
    "invalid geometry warning count",
  );
  const lowTextCount = integer(
    counts["pdf.low_text_density"],
    "low text warning count",
  );
  if (invalidGeometryCount + lowTextCount !== warningCount) {
    throw new Error("Warning code counts differ from the queue count");
  }
  if (
    records.filter((record) => record.code === "pdf.invalid_block_geometry")
      .length !== invalidGeometryCount ||
    records.filter((record) => record.code === "pdf.low_text_density")
      .length !== lowTextCount
  ) {
    throw new Error("Warning records differ from the declared code counts");
  }
  const warningIds = new Set(records.map((record) => record.warning_id));
  if (warningIds.size !== records.length) {
    throw new Error("Warning review queue contains duplicate warning identities");
  }
  const reasonCountsValue = object(
    queue.invalid_geometry_reason_counts,
    "invalid_geometry_reason_counts",
  );
  const negativeCoordinateCount = integer(
    reasonCountsValue.negative_coordinate,
    "negative coordinate count",
  );
  const outsidePageCount = integer(
    reasonCountsValue.outside_page,
    "outside page count",
  );
  if (negativeCoordinateCount + outsidePageCount !== invalidGeometryCount) {
    throw new Error("Geometry reason counts differ from the geometry warnings");
  }
  if (
    records.filter((record) => record.geometry_reason === "negative_coordinate")
      .length !== negativeCoordinateCount ||
    records.filter((record) => record.geometry_reason === "outside_page")
      .length !== outsidePageCount
  ) {
    throw new Error("Geometry warning records differ from reason counts");
  }
  const pagesWithWarnings = new Set(records.map((record) => record.page_index));
  const lowTextPages = new Set(
    records
      .filter((record) => record.code === "pdf.low_text_density")
      .map((record) => record.page_index),
  );
  const invalidGeometryPages = new Set(
    records
      .filter((record) => record.code === "pdf.invalid_block_geometry")
      .map((record) => record.page_index),
  );
  const warningsByPage = new Map<number, number>();
  for (const record of records) {
    warningsByPage.set(
      record.page_index,
      (warningsByPage.get(record.page_index) ?? 0) + 1,
    );
  }
  const maximumWarningsOnOnePage = Math.max(0, ...warningsByPage.values());
  const declaredPagesWithWarnings = integer(
    queue.pages_with_warnings,
    "pages_with_warnings",
  );
  const declaredLowTextPages = integer(
    queue.low_text_density_page_count,
    "low_text_density_page_count",
  );
  const declaredInvalidGeometryPages = integer(
    queue.invalid_geometry_page_count,
    "invalid_geometry_page_count",
  );
  const declaredMaximumWarnings = integer(
    queue.maximum_warnings_on_one_page,
    "maximum_warnings_on_one_page",
  );
  if (
    declaredPagesWithWarnings !== pagesWithWarnings.size ||
    declaredLowTextPages !== lowTextPages.size ||
    declaredInvalidGeometryPages !== invalidGeometryPages.size ||
    declaredMaximumWarnings !== maximumWarningsOnOnePage
  ) {
    throw new Error("Declared warning page totals differ from the records");
  }
  const queueId = matchingString(queue.queue_id, QUEUE_ID, "queue_id");
  const sourceBlobId = matchingString(
    queue.source_blob_id,
    BLOB_ID,
    "source_blob_id",
  );
  const publicationId = matchingString(
    queue.publication_id,
    PUBLICATION_ID,
    "publication_id",
  );
  const extractionManifestId = matchingString(
    queue.extraction_manifest_id,
    MANIFEST_ID,
    "extraction_manifest_id",
  );
  const recordKind = string(queue.record_kind, "record_kind");
  if (recordKind !== "private-reference-extraction-warning-review-queue") {
    throw new Error("Warning review queue has an unsupported record kind");
  }
  const authority = string(queue.authority, "authority");
  if (authority !== "references-review-queue-only") {
    throw new Error("Warning review queue has unsupported authority");
  }
  return {
    queue_id: queueId,
    record_kind: recordKind,
    source_blob_id: sourceBlobId,
    publication_id: publicationId,
    extraction_manifest_id: extractionManifestId,
    warning_count: warningCount,
    warning_code_counts: {
      "pdf.invalid_block_geometry": invalidGeometryCount,
      "pdf.low_text_density": lowTextCount,
    },
    invalid_geometry_reason_counts: {
      negative_coordinate: negativeCoordinateCount,
      outside_page: outsidePageCount,
    },
    pages_with_warnings: declaredPagesWithWarnings,
    low_text_density_page_count: declaredLowTextPages,
    invalid_geometry_page_count: declaredInvalidGeometryPages,
    maximum_warnings_on_one_page: declaredMaximumWarnings,
    records,
    authority,
    limitations: array(queue.limitations, "limitations").map((item) =>
      string(item, "limitation"),
    ),
  };
}

export async function parseExtractionWarningReviewQueueFile(
  file: File,
): Promise<ExtractionWarningReviewQueue> {
  if (file.size <= 0 || file.size > EXTRACTION_WARNING_QUEUE_MAX_BYTES) {
    throw new Error("Warning review queue file is outside its byte limit");
  }
  const bytes = await readBlobBytes(file);
  let text: string;
  try {
    text = new TextDecoder("utf-8", { fatal: true }).decode(bytes);
  } catch {
    throw new Error("Warning review queue must be UTF-8 JSON");
  }
  let value: unknown;
  try {
    value = JSON.parse(text) as unknown;
  } catch {
    throw new Error("Warning review queue must be valid JSON");
  }
  return parseExtractionWarningReviewQueue(value);
}

export async function verifyReviewPdf(
  file: File,
  expectedSourceBlobId: string,
  digest?: (bytes: Uint8Array) => Promise<string>,
): Promise<void> {
  if (file.size <= 0 || file.size > REVIEW_PDF_MAX_BYTES) {
    throw new Error("Selected PDF is outside its byte limit");
  }
  const bytes = await readBlobBytes(file);
  if (
    bytes.length < 5 ||
    new TextDecoder("ascii").decode(bytes.subarray(0, 5)) !== "%PDF-"
  ) {
    throw new Error("Selected file is not a PDF");
  }
  const expected = expectedSourceBlobId.replace("blob:sha256:", "");
  if ((await (digest ?? sha256Hex)(bytes)) !== expected) {
    throw new Error("Selected PDF does not match the warning review queue");
  }
}

export async function sha256Hex(bytes: Uint8Array): Promise<string> {
  const digest = await globalThis.crypto.subtle.digest(
    "SHA-256",
    Uint8Array.from(bytes).buffer,
  );
  return [...new Uint8Array(digest)]
    .map((value) => value.toString(16).padStart(2, "0"))
    .join("");
}

function parseRecord(value: unknown): ExtractionWarningReviewRecord {
  const record = object(value, "warning review record");
  const code = string(record.code, "warning code");
  if (
    code !== "pdf.invalid_block_geometry" &&
    code !== "pdf.low_text_density"
  ) {
    throw new Error("Warning review record has an unsupported code");
  }
  const severity = string(record.severity, "warning severity");
  if (severity !== "warning") {
    throw new Error("Warning review record has unsupported severity");
  }
  const disposition = string(
    record.review_disposition,
    "review_disposition",
  );
  if (disposition !== "unreviewed") {
    throw new Error("Warning review queue must contain unreviewed records");
  }
  const recovery = string(record.suggested_recovery, "suggested_recovery");
  if (
    recovery !== "bounded-rendered-page-review" &&
    recovery !== "bounded-ocr-review"
  ) {
    throw new Error("Warning review record has unsupported recovery");
  }
  const pageIndex = integer(record.page_index, "page_index");
  const geometryReason = nullableString(
    record.geometry_reason,
    "geometry_reason",
  );
  const characterCount = nullableInteger(
    record.character_count,
    "character_count",
  );
  if (
    code === "pdf.invalid_block_geometry" &&
    (recovery !== "bounded-rendered-page-review" ||
      (geometryReason !== "negative_coordinate" &&
        geometryReason !== "outside_page") ||
      characterCount !== null)
  ) {
    throw new Error("Invalid geometry warning fields are inconsistent");
  }
  if (
    code === "pdf.low_text_density" &&
    (recovery !== "bounded-ocr-review" ||
      geometryReason !== null ||
      characterCount === null)
  ) {
    throw new Error("Low text density warning fields are inconsistent");
  }
  return {
    warning_id: matchingString(record.warning_id, WARNING_ID, "warning_id"),
    code,
    severity,
    page_index: pageIndex,
    source_object_ids: array(
      record.source_object_ids,
      "source_object_ids",
    ).map((item) => string(item, "source_object_id")),
    geometry_reason: geometryReason,
    character_count: characterCount,
    review_disposition: disposition,
    suggested_recovery: recovery,
  };
}

async function readBlobBytes(blob: Blob): Promise<Uint8Array> {
  const arrayBuffer = (
    blob as unknown as { arrayBuffer?: () => Promise<ArrayBuffer> }
  ).arrayBuffer;
  if (arrayBuffer !== undefined) {
    return new Uint8Array(await arrayBuffer.call(blob));
  }
  return await new Promise<Uint8Array>((resolve, reject) => {
    const reader = new FileReader();
    reader.onerror = () => reject(new Error("Selected file could not be read"));
    reader.onload = () => {
      if (!(reader.result instanceof ArrayBuffer)) {
        reject(new Error("Selected file could not be read"));
        return;
      }
      resolve(new Uint8Array(reader.result));
    };
    reader.readAsArrayBuffer(blob);
  });
}

function object(value: unknown, label: string): Record<string, unknown> {
  if (typeof value !== "object" || value === null || Array.isArray(value)) {
    throw new Error(`${label} must be an object`);
  }
  return value as Record<string, unknown>;
}

function array(value: unknown, label: string): unknown[] {
  if (!Array.isArray(value)) throw new Error(`${label} must be an array`);
  return value;
}

function string(value: unknown, label: string): string {
  if (typeof value !== "string" || value.length === 0) {
    throw new Error(`${label} must be a nonempty string`);
  }
  return value;
}

function matchingString(
  value: unknown,
  pattern: RegExp,
  label: string,
): string {
  const result = string(value, label);
  if (!pattern.test(result)) throw new Error(`${label} is invalid`);
  return result;
}

function integer(value: unknown, label: string): number {
  if (!Number.isSafeInteger(value) || (value as number) < 0) {
    throw new Error(`${label} must be a nonnegative integer`);
  }
  return value as number;
}

function nullableString(value: unknown, label: string): string | null {
  return value === null ? null : string(value, label);
}

function nullableInteger(value: unknown, label: string): number | null {
  return value === null ? null : integer(value, label);
}
