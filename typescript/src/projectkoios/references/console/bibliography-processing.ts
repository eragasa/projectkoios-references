export interface BibliographyProcessingRequest {
  readonly repository_id: string;
  readonly source_path: string;
  readonly source_revision?: string | null;
  readonly bibliography_text: string;
}

export interface CoreTuple<Value> {
  readonly __projectkoios_type__: "tuple";
  readonly items: readonly Value[];
}

export interface BibliographyProcessingEntry {
  readonly entry_index: number;
  readonly citekey: string;
  readonly entry_type: string;
  readonly title: string | null;
  readonly authors: CoreTuple<string>;
  readonly year: string | null;
  readonly doi: string | null;
  readonly isbn: string | null;
  readonly url: string | null;
  readonly eprint: string | null;
  readonly observation_id: string;
  readonly candidate_id: string;
  readonly status: "proposed-noncanonical";
}

export interface BibliographyProcessingDiagnostic {
  readonly code:
    | "missing-author"
    | "missing-identifier"
    | "missing-title"
    | "missing-year";
  readonly message: string;
  readonly entry_index: number;
  readonly citekey: string;
  readonly severity: "warning";
}

export interface BibliographyProcessingResult {
  readonly schema_version: 1;
  readonly contract_id: "projectkoios.references.bibliography-processing";
  readonly contract_version: "0.2.0";
  readonly request_id: string;
  readonly result_id: string;
  readonly repository_id: string;
  readonly source_path: string;
  readonly source_revision: string | null;
  readonly bibliography_sha256: string;
  readonly bibliography_byte_size: number;
  readonly parser_identity: string;
  readonly effective_limits_id: string;
  readonly entries: CoreTuple<BibliographyProcessingEntry>;
  readonly diagnostics: CoreTuple<BibliographyProcessingDiagnostic>;
}

export interface BibliographyProcessor {
  process(
    request: BibliographyProcessingRequest,
  ): Promise<BibliographyProcessingResult>;
}

export interface BibliographyHttpTransportOptions {
  readonly endpoint?: string;
  readonly fetch?: typeof globalThis.fetch;
}

const CONTRACT_ID = "projectkoios.references.bibliography-processing";
const CONTRACT_VERSION = "0.2.0";
const MAX_BIBLIOGRAPHY_BYTES = 50_000_000;
const MAX_ENTRIES = 10_000;
const MAX_TEXT_BYTES = 65_536;
const SAFE_ID = /^[A-Za-z0-9][A-Za-z0-9._:+-]{0,511}$/;
const CONTENT_ID = /^[a-z][a-z0-9.-]*:sha256:[0-9a-f]{64}$/;
const CITEKEY = /^[A-Za-z][A-Za-z0-9._-]{0,199}$/;
const WINDOWS_RESERVED = new Set([
  "CON",
  "PRN",
  "AUX",
  "NUL",
  ...Array.from({ length: 9 }, (_, index) => `COM${index + 1}`),
  ...Array.from({ length: 9 }, (_, index) => `LPT${index + 1}`),
]);

export class HttpBibliographyProcessor implements BibliographyProcessor {
  readonly #endpoint: string;
  readonly #fetch: typeof globalThis.fetch;

  constructor(options: BibliographyHttpTransportOptions = {}) {
    this.#endpoint = options.endpoint ?? "/api/bibliographies/process";
    this.#fetch = options.fetch ?? globalThis.fetch.bind(globalThis);
  }

  async process(
    request: BibliographyProcessingRequest,
  ): Promise<BibliographyProcessingResult> {
    const sourceRevision = request.source_revision ?? null;
    if (
      !matchesEntire(SAFE_ID, request.repository_id) ||
      !isSourcePath(request.source_path) ||
      !isSourceRevision(sourceRevision) ||
      !isExactUnicode(request.bibliography_text)
    ) {
      throw new Error("Bibliography processing request is invalid");
    }
    const response = await this.#fetch(this.#endpoint, {
      method: "POST",
      headers: {
        accept: "application/json",
        "content-type": "application/json",
      },
      body: JSON.stringify({
        repository_id: request.repository_id,
        source_path: request.source_path,
        source_revision: sourceRevision,
        bibliography_base64: utf8Base64(request.bibliography_text),
      }),
    });
    if (!response.ok) {
      throw new Error(`Bibliography processing failed (${response.status})`);
    }
    const value: unknown = await response.json();
    const result = validateResult(value);
    await validateCorrelation(result, request);
    return result;
  }
}

function validateResult(value: unknown): BibliographyProcessingResult {
  if (!isRecord(value)) {
    throw invalidResult();
  }
  if (
    !hasExactKeys(value, [
      "bibliography_byte_size",
      "bibliography_sha256",
      "contract_id",
      "contract_version",
      "diagnostics",
      "effective_limits_id",
      "entries",
      "parser_identity",
      "repository_id",
      "request_id",
      "result_id",
      "schema_version",
      "source_path",
      "source_revision",
    ]) ||
    value.schema_version !== 1 ||
    value.contract_id !== CONTRACT_ID ||
    value.contract_version !== CONTRACT_VERSION ||
    !isContentId(value.request_id, "bibliography-processing-request") ||
    !isContentId(value.result_id, "bibliography-processing-result") ||
    typeof value.repository_id !== "string" ||
    !matchesEntire(SAFE_ID, value.repository_id) ||
    typeof value.source_path !== "string" ||
    !isSourcePath(value.source_path) ||
    !isSourceRevision(value.source_revision) ||
    typeof value.bibliography_sha256 !== "string" ||
    !/^[0-9a-f]{64}$/.test(value.bibliography_sha256) ||
    typeof value.bibliography_byte_size !== "number" ||
    !Number.isSafeInteger(value.bibliography_byte_size) ||
    value.bibliography_byte_size < 1 ||
    value.bibliography_byte_size > MAX_BIBLIOGRAPHY_BYTES ||
    typeof value.parser_identity !== "string" ||
    !isBoundedText(value.parser_identity) ||
    !isContentId(value.effective_limits_id) ||
    !isCoreTuple(value.entries) ||
    value.entries.items.length < 1 ||
    value.entries.items.length > MAX_ENTRIES ||
    !value.entries.items.every(isEntry) ||
    !isCoreTuple(value.diagnostics) ||
    !value.diagnostics.items.every(isDiagnostic)
  ) {
    throw invalidResult();
  }
  const entries = value.entries.items;
  const diagnostics = value.diagnostics.items;
  const entryKeys = new Set<string>();
  const citekeys = new Set<string>();
  if (
    entries.some((entry, index) => {
      const key = `${entry.entry_index}:${entry.citekey}`;
      if (entry.entry_index !== index || citekeys.has(entry.citekey)) {
        return true;
      }
      entryKeys.add(key);
      citekeys.add(entry.citekey);
      return false;
    })
  ) {
    throw invalidResult();
  }
  const diagnosticKeys = diagnostics.map(
    (item) => `${item.entry_index}:${item.code}`,
  );
  const sortedDiagnosticKeys = [...diagnostics]
    .sort(
      (left, right) =>
        left.entry_index - right.entry_index || compareText(left.code, right.code),
    )
    .map((item) => `${item.entry_index}:${item.code}`);
  if (
    diagnostics.length > entries.length * 4 ||
    new Set(diagnosticKeys).size !== diagnosticKeys.length ||
    diagnosticKeys.some((key, index) => key !== sortedDiagnosticKeys[index]) ||
    diagnostics.some(
      (item) => !entryKeys.has(`${item.entry_index}:${item.citekey}`),
    )
  ) {
    throw invalidResult();
  }
  return value as unknown as BibliographyProcessingResult;
}

async function validateCorrelation(
  result: BibliographyProcessingResult,
  request: BibliographyProcessingRequest,
): Promise<void> {
  const sourceRevision = request.source_revision ?? null;
  const bibliographyBytes = new TextEncoder().encode(request.bibliography_text);
  const bibliographySha256 = await sha256Hex(bibliographyBytes);
  const expectedRequestId = await contentIdentity(
    "bibliography-processing-request",
    {
      bibliography_byte_size: bibliographyBytes.byteLength,
      bibliography_sha256: bibliographySha256,
      contract_id: CONTRACT_ID,
      contract_version: CONTRACT_VERSION,
      repository_id: request.repository_id,
      schema_version: 1,
      source_path: request.source_path,
      source_revision: sourceRevision,
    },
  );
  const expectedResultId = await contentIdentity(
    "bibliography-processing-result",
    {
      bibliography_byte_size: result.bibliography_byte_size,
      bibliography_sha256: result.bibliography_sha256,
      contract_id: result.contract_id,
      contract_version: result.contract_version,
      diagnostics: result.diagnostics,
      effective_limits_id: result.effective_limits_id,
      entries: result.entries,
      parser_identity: result.parser_identity,
      repository_id: result.repository_id,
      request_id: result.request_id,
      schema_version: result.schema_version,
      source_path: result.source_path,
      source_revision: result.source_revision,
    },
  );
  if (
    result.repository_id !== request.repository_id ||
    result.source_path !== request.source_path ||
    result.source_revision !== sourceRevision ||
    result.bibliography_byte_size !== bibliographyBytes.byteLength ||
    result.bibliography_sha256 !== bibliographySha256 ||
    result.request_id !== expectedRequestId ||
    result.result_id !== expectedResultId
  ) {
    throw invalidResult();
  }
}

function isDiagnostic(
  value: unknown,
): value is BibliographyProcessingDiagnostic {
  return (
    isRecord(value) &&
    hasExactKeys(value, [
      "citekey",
      "code",
      "entry_index",
      "message",
      "severity",
    ]) &&
    typeof value.code === "string" &&
    [
      "missing-author",
      "missing-identifier",
      "missing-title",
      "missing-year",
    ].includes(value.code) &&
    typeof value.message === "string" &&
    isBoundedText(value.message) &&
    typeof value.entry_index === "number" &&
    Number.isSafeInteger(value.entry_index) &&
    value.entry_index >= 0 &&
    value.entry_index < MAX_ENTRIES &&
    typeof value.citekey === "string" &&
    isCitekey(value.citekey) &&
    value.severity === "warning"
  );
}

function isEntry(value: unknown): value is BibliographyProcessingEntry {
  return (
    isRecord(value) &&
    hasExactKeys(value, [
      "authors",
      "candidate_id",
      "citekey",
      "doi",
      "entry_index",
      "entry_type",
      "eprint",
      "isbn",
      "observation_id",
      "status",
      "title",
      "url",
      "year",
    ]) &&
    typeof value.entry_index === "number" &&
    Number.isSafeInteger(value.entry_index) &&
    value.entry_index >= 0 &&
    value.entry_index < MAX_ENTRIES &&
    typeof value.citekey === "string" &&
    isCitekey(value.citekey) &&
    typeof value.entry_type === "string" &&
    isBoundedText(value.entry_type) &&
    isOptionalBoundedText(value.title) &&
    isCoreTuple(value.authors) &&
    value.authors.items.every(
      (author) => typeof author === "string" && isBoundedText(author),
    ) &&
    isOptionalBoundedText(value.year) &&
    isOptionalBoundedText(value.doi) &&
    isOptionalBoundedText(value.isbn) &&
    isOptionalBoundedText(value.url) &&
    isOptionalBoundedText(value.eprint) &&
    isContentId(value.observation_id, "bibliography-observation") &&
    isContentId(value.candidate_id, "reference-candidate") &&
    value.status === "proposed-noncanonical"
  );
}

function isCoreTuple(value: unknown): value is CoreTuple<unknown> {
  return (
    isRecord(value) &&
    hasExactKeys(value, ["__projectkoios_type__", "items"]) &&
    value.__projectkoios_type__ === "tuple" &&
    Array.isArray(value.items)
  );
}

function isContentId(value: unknown, prefix?: string): value is string {
  if (typeof value !== "string" || !matchesEntire(CONTENT_ID, value)) {
    return false;
  }
  return prefix === undefined || value.startsWith(`${prefix}:sha256:`);
}

function isSourceRevision(value: unknown): value is string | null {
  return (
    value === null ||
    (typeof value === "string" &&
      value.length > 0 &&
      isExactUnicode(value) &&
      utf8Length(value) <= 512 &&
      !hasControlCharacter(value))
  );
}

function isSourcePath(value: string): boolean {
  if (
    value.length === 0 ||
    !isExactUnicode(value) ||
    value.normalize("NFC") !== value ||
    utf8Length(value) > 4_096 ||
    value.startsWith("/") ||
    value.startsWith("\\") ||
    value.includes("\\")
  ) {
    return false;
  }
  return value.split("/").every((part) => {
    const stem = part.split(".", 1)[0] ?? "";
    return (
      part !== "" &&
      part !== "." &&
      part !== ".." &&
      !part.endsWith(" ") &&
      !part.endsWith(".") &&
      ![...part].some(
        (character) =>
          (character.codePointAt(0) ?? 0) < 32 ||
          '<>:"\\|?*'.includes(character),
      ) &&
      !WINDOWS_RESERVED.has(stem.toUpperCase())
    );
  });
}

function isCitekey(value: string): boolean {
  return (
    matchesEntire(CITEKEY, value) &&
    !value.endsWith(".") &&
    !WINDOWS_RESERVED.has((value.split(".", 1)[0] ?? "").toUpperCase()) &&
    value.normalize("NFC") === value
  );
}

function isOptionalBoundedText(value: unknown): value is string | null {
  return value === null || (typeof value === "string" && isBoundedText(value));
}

function isBoundedText(value: string): boolean {
  return (
    value.length > 0 &&
    isExactUnicode(value) &&
    !hasControlCharacter(value) &&
    utf8Length(value) <= MAX_TEXT_BYTES
  );
}

function hasControlCharacter(value: string): boolean {
  return [...value].some((character) => (character.codePointAt(0) ?? 0) < 32);
}

function isExactUnicode(value: string): boolean {
  const bytes = new TextEncoder().encode(value);
  return (
    new TextDecoder("utf-8", { fatal: true, ignoreBOM: true }).decode(bytes) ===
    value
  );
}

function utf8Length(value: string): number {
  return new TextEncoder().encode(value).byteLength;
}

function utf8Base64(value: string): string {
  const bytes = new TextEncoder().encode(value);
  const chunks: string[] = [];
  const chunkSize = 32_768;
  for (let offset = 0; offset < bytes.byteLength; offset += chunkSize) {
    chunks.push(
      String.fromCharCode(...bytes.subarray(offset, offset + chunkSize)),
    );
  }
  return btoa(chunks.join(""));
}

function compareText(left: string, right: string): number {
  return left < right ? -1 : left > right ? 1 : 0;
}

async function contentIdentity(
  prefix: string,
  value: Record<string, unknown>,
): Promise<string> {
  const wire = new TextEncoder().encode(`${canonicalJson(value)}\n`);
  return `${prefix}:sha256:${await sha256Hex(wire)}`;
}

async function sha256Hex(content: Uint8Array): Promise<string> {
  const copy = new Uint8Array(content.byteLength);
  copy.set(content);
  const digest = await globalThis.crypto.subtle.digest("SHA-256", copy.buffer);
  return [...new Uint8Array(digest)]
    .map((value) => value.toString(16).padStart(2, "0"))
    .join("");
}

function canonicalJson(value: unknown, depth = 0): string {
  if (value === null) {
    return "null";
  }
  if (typeof value === "string") {
    return pythonJsonString(value);
  }
  if (typeof value === "number" && Number.isSafeInteger(value)) {
    return String(value);
  }
  if (typeof value === "boolean") {
    return value ? "true" : "false";
  }
  if (Array.isArray(value)) {
    if (value.length === 0) {
      return "[]";
    }
    const indent = "  ".repeat(depth + 1);
    const closing = "  ".repeat(depth);
    return `[\n${value
      .map((item) => `${indent}${canonicalJson(item, depth + 1)}`)
      .join(",\n")}\n${closing}]`;
  }
  if (isRecord(value)) {
    const entries = Object.entries(value).sort(([left], [right]) =>
      compareText(left, right),
    );
    if (entries.length === 0) {
      return "{}";
    }
    const indent = "  ".repeat(depth + 1);
    const closing = "  ".repeat(depth);
    return `{\n${entries
      .map(
        ([key, item]) =>
          `${indent}${pythonJsonString(key)}: ${canonicalJson(item, depth + 1)}`,
      )
      .join(",\n")}\n${closing}}`;
  }
  throw invalidResult();
}

function pythonJsonString(value: string): string {
  let wire = '"';
  for (const character of value) {
    const codePoint = character.codePointAt(0);
    if (codePoint === undefined) {
      throw invalidResult();
    }
    const escaped = pythonJsonEscape(codePoint);
    if (escaped !== null) {
      wire += escaped;
    } else if (codePoint < 32 || codePoint > 126) {
      if (codePoint <= 0xffff) {
        wire += `\\u${codePoint.toString(16).padStart(4, "0")}`;
      } else {
        const adjusted = codePoint - 0x10000;
        const high = 0xd800 + (adjusted >> 10);
        const low = 0xdc00 + (adjusted & 0x3ff);
        wire += `\\u${high.toString(16)}\\u${low.toString(16)}`;
      }
    } else {
      wire += character;
    }
  }
  return `${wire}"`;
}

function pythonJsonEscape(codePoint: number): string | null {
  switch (codePoint) {
    case 8:
      return "\\b";
    case 9:
      return "\\t";
    case 10:
      return "\\n";
    case 12:
      return "\\f";
    case 13:
      return "\\r";
    case 34:
      return '\\"';
    case 92:
      return "\\\\";
    default:
      return null;
  }
}

function matchesEntire(pattern: RegExp, value: string): boolean {
  return pattern.exec(value)?.[0] === value;
}

function hasExactKeys(
  value: Record<string, unknown>,
  expected: readonly string[],
): boolean {
  const actual = Object.keys(value).sort();
  const exact = [...expected].sort();
  return (
    actual.length === exact.length &&
    actual.every((key, index) => key === exact[index])
  );
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function invalidResult(): Error {
  return new Error("Bibliography processing returned an invalid result");
}
