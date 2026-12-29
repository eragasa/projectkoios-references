import { MAX_SOURCE_REVISION_LENGTH } from "./passage-selection.js";
import { EXACT_BINDING_ID, READER_BINDINGS_PATH } from "./reader-binding.js";

export const MAX_PHYSICAL_PAGE_NUMBER = 999_999;
export const SAVED_PAGE_ERROR = {
  NOT_ALLOWED: "page_content_not_allowed",
  UNKNOWN_BINDING: "unknown_binding",
  NOT_FOUND: "processing_page_not_found",
  ARTIFACT_INVALID: "processing_page_artifact_invalid",
  READER_UNAVAILABLE: "processing_page_reader_unavailable",
} as const;
type SavedPageErrorCode = typeof SAVED_PAGE_ERROR[keyof typeof SAVED_PAGE_ERROR];
const SAVED_PAGE_ERROR_CODES: ReadonlySet<unknown> = new Set(Object.values(SAVED_PAGE_ERROR));
const AUTOMATIC_UNREVIEWED = "automatic_unreviewed";

function isSavedPageErrorCode(value: unknown): value is SavedPageErrorCode {
  return SAVED_PAGE_ERROR_CODES.has(value);
}

export class SavedPageLoadError extends Error {
  readonly code: SavedPageErrorCode | "saved_page_unavailable";

  constructor(code: SavedPageLoadError["code"]) {
    super(code);
    this.name = "SavedPageLoadError";
    this.code = code;
  }
}

export interface SavedPageWarning {
  readonly code: string;
  readonly severity: "info" | "warning" | "error";
  readonly message: string;
  readonly suggestedRecovery: string | null;
}

export interface SavedPageLayout {
  readonly classification: "empty" | "one_column" | "multi_column" | "ambiguous";
  readonly warnings: readonly SavedPageWarning[];
  readonly reviewStatus: typeof AUTOMATIC_UNREVIEWED;
}

export interface SavedPage {
  readonly bindingId: string;
  readonly pageNumber: number;
  readonly printedPageLabel: string | null;
  readonly sourceRevision: string;
  readonly text: string;
  readonly layout: SavedPageLayout | null;
}

function record(value: unknown): Record<string, unknown> {
  if (typeof value !== "object" || value === null || Array.isArray(value)) {
    throw new Error("Expected a saved-page record");
  }
  return value as Record<string, unknown>;
}

function exactUtf8(value: string): boolean {
  return new TextDecoder("utf-8", { fatal: true, ignoreBOM: true }).decode(new TextEncoder().encode(value)) === value;
}

function boundedText(value: unknown, maximum: number, minimum = 1): string {
  if (
    typeof value !== "string" ||
    value.length < minimum ||
    value.length > maximum ||
    !exactUtf8(value)
  ) {
    throw new Error("Invalid saved-page text");
  }
  return value;
}

function decodeWarning(value: unknown): SavedPageWarning {
  const data = record(value);
  if (
    (data.severity !== "info" && data.severity !== "warning" && data.severity !== "error") ||
    (data.suggested_recovery !== null && typeof data.suggested_recovery !== "string")
  ) {
    throw new Error("Invalid saved-page warning");
  }
  const suggestedRecovery = data.suggested_recovery === null
    ? null
    : boundedText(data.suggested_recovery, 4_096);
  return {
    code: boundedText(data.code, 256),
    severity: data.severity,
    message: boundedText(data.message, 4_096),
    suggestedRecovery,
  };
}

function decodeLayout(value: unknown): SavedPageLayout | null {
  if (value === null) return null;
  const data = record(value);
  if (
    data.classification !== "empty" &&
    data.classification !== "one_column" &&
    data.classification !== "multi_column" &&
    data.classification !== "ambiguous"
  ) {
    throw new Error("Invalid saved-page classification");
  }
  if (data.review_status !== AUTOMATIC_UNREVIEWED || !Array.isArray(data.warnings)) {
    throw new Error("Invalid saved-page layout status");
  }
  if (data.warnings.length > 1_024) {
    throw new Error("Too many saved-page warnings");
  }
  return {
    classification: data.classification,
    warnings: data.warnings.map(decodeWarning),
    reviewStatus: AUTOMATIC_UNREVIEWED,
  };
}

function decodePage(value: unknown, bindingId: string, pageNumber: number): SavedPage {
  const data = record(value);
  if (
    data.binding_id !== bindingId ||
    data.page_number !== pageNumber ||
    (data.printed_page_label !== null && typeof data.printed_page_label !== "string")
  ) {
    throw new Error("Mismatched saved-page response");
  }
  return {
    bindingId,
    pageNumber,
    printedPageLabel: data.printed_page_label === null
      ? null
      : boundedText(data.printed_page_label, 4_096, 0),
    sourceRevision: boundedText(data.source_revision, MAX_SOURCE_REVISION_LENGTH),
    text: boundedText(data.text, 16_000_000, 0),
    layout: decodeLayout(data.layout),
  };
}

async function errorCode(response: Response): Promise<SavedPageLoadError["code"]> {
  try {
    const data = record(await response.json());
    if (isSavedPageErrorCode(data.detail)) {
      return data.detail;
    }
  } catch {
    // The public error remains sanitized when the response is not decodable.
  }
  return "saved_page_unavailable";
}

export async function loadSavedPage(
  bindingId: string,
  pageNumber: number,
  signal: AbortSignal,
): Promise<SavedPage> {
  if (
    !EXACT_BINDING_ID.test(bindingId) ||
    !Number.isSafeInteger(pageNumber) ||
    pageNumber < 1 ||
    pageNumber > MAX_PHYSICAL_PAGE_NUMBER
  ) {
    throw new Error("Expected an exact binding and physical page number");
  }
  const response = await fetch(
    `${READER_BINDINGS_PATH}/${encodeURIComponent(bindingId)}/pages/${String(pageNumber)}`,
    { signal, cache: "no-store" },
  );
  if (!response.ok) throw new SavedPageLoadError(await errorCode(response));
  return decodePage(await response.json(), bindingId, pageNumber);
}
