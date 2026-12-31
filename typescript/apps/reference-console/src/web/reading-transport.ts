// Private console projections. Semantic records and access decisions stay on the server.
export type ReadingView = Readonly<{
  opening: string;
  source: string;
  transcript: string;
  limitations: readonly string[];
  spans: readonly string[];
  html: string;
}>;

export type PreviewView = Readonly<{ filename: string; html: string }>;

type FailureOutcome = Readonly<{ message: string; retainDraft: boolean }>;

const unavailable: FailureOutcome = {
  message: "Reading is unavailable. Open the transcript again.",
  retainDraft: false,
};

const closedOpenings = {
  "subject-unavailable": {
    message: "This reference is not available in the configured scope.", retainDraft: false,
  },
  "transcript-unavailable": {
    message: "No transcript is available for this opening.", retainDraft: false,
  },
  "unsupported-owner-evidence": {
    message: "The evidence for this opening is not supported.", retainDraft: false,
  },
  "stale-correlation": {
    message: "The evidence does not match this opening. Open the transcript again.", retainDraft: false,
  },
} as const satisfies Record<string, FailureOutcome>;

type ClosedDisposition = keyof typeof closedOpenings;
type TransportResult<T> =
  | Readonly<{ kind: "closed"; disposition: ClosedDisposition }>
  | Readonly<{ kind: "view"; view: T }>;

// Only a recognized input rejection on preview permits continued editing.
// Unknown payloads, unexpected status/code pairs and network failures fail closed.
const outcomes = new Map<string, FailureOutcome>([
  ...Object.entries(closedOpenings).map(([code, outcome]) => [`200:${code}`, outcome] as const),
  ["409:stale-correlation", closedOpenings["stale-correlation"]],
  ["409:identity-conflict", {
    message: "The evidence conflicts with this opening.", retainDraft: false,
  }],
  ["502:malformed-owner-evidence", {
    message: "The transcript evidence could not be verified.", retainDraft: false,
  }],
  ["503:capability-unavailable", unavailable],
  ["503:reading-unavailable", unavailable],
  ["413:projection-too-large", {
    message: "This presentation exceeds the local display limit.", retainDraft: false,
  }],
  ["413:request-too-large", {
    message: "The draft exceeds the local request limit.", retainDraft: true,
  }],
  ["422:invalid-request", {
    message: "Check the section, selection and draft fields.", retainDraft: true,
  }],
]);

export class ReadingFailure extends Error {
  readonly outcome: FailureOutcome;

  constructor(code = "", status = 0) {
    const outcome = outcomes.get(`${status}:${code}`);
    super(outcome ? code : "reading-unavailable");
    this.outcome = outcome ?? unavailable;
  }
}

export function failureOutcome(error: unknown): FailureOutcome {
  return error instanceof ReadingFailure ? error.outcome : unavailable;
}

export function failureMessage(error: unknown): string {
  return failureOutcome(error).message;
}

const maximumBytes = 2 * 1024 * 1024;
const openingId = /^reference-transcript-open-result:sha256:[0-9a-f]{64}$/;
const basename = /^[A-Za-z0-9_-]+_notes(?:\.\d\d){1,3}\.md$/;

class ReadingTransport {
  private isClosedDisposition(value: unknown): value is ClosedDisposition {
    return typeof value === "string" && Object.hasOwn(closedOpenings, value);
  }

  private text(value: unknown, maximum: number): value is string {
    return typeof value === "string" && value.length > 0 && value.length <= maximum;
  }

  private strings(value: unknown, maximum: number): value is readonly string[] {
    return Array.isArray(value) && value.length <= 4096 && value.every((s) => this.text(s, maximum));
  }

  private validLimitations(value: unknown): value is readonly string[] {
    // An incomplete transcript needs at least one reason. Count Unicode code
    // points, not UTF-16 units, and use the source's whitespace definition.
    return this.strings(value, 8192) && value.length > 0 && value.every((reason) =>
      Array.from(reason).length <= 4096 && /[^\p{White_Space}\u001c-\u001f]/u.test(reason),
    );
  }

  private isObject(data: unknown): data is Readonly<Record<string, unknown>> {
    return typeof data === "object" && data !== null && !Array.isArray(data);
  }

  private async post(
    operation: "open" | "preview",
    body: Readonly<Record<string, unknown>>,
  ): Promise<TransportResult<Readonly<Record<string, unknown>>>> {
    const response = await fetch(`/api/reading/${operation}`, {
      method: "POST",
      cache: "no-store",
      mode: "same-origin",
      credentials: "omit",
      redirect: "error",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    if (response.headers.get("content-type") !== "application/json") throw new ReadingFailure();
    const bytes = await response.arrayBuffer();
    if (bytes.byteLength > maximumBytes) throw new ReadingFailure();
    const data: unknown = JSON.parse(new TextDecoder("utf-8", { fatal: true }).decode(bytes));
    if (!this.isObject(data)) throw new ReadingFailure();
    if (response.status !== 200) {
      if (Object.keys(data).length !== 1 || !this.text(data.detail, 64)) throw new ReadingFailure();
      throw new ReadingFailure(data.detail, response.status);
    }
    if (data.disposition !== undefined && data.disposition !== "available") {
      if (Object.keys(data).length !== 1 || !this.isClosedDisposition(data.disposition)) {
        throw new ReadingFailure();
      }
      return { kind: "closed", disposition: data.disposition };
    }
    return { kind: "view", view: data };
  }

  async open(): Promise<TransportResult<ReadingView>> {
    const result = await this.post("open", {});
    if (result.kind === "closed") return result;
    const { view } = result;
    const { opening, source, transcript, limitations, spans, html } = view;
    if (
      Object.keys(view).length !== 8 || view.disposition !== "available" || view.complete !== false ||
      !this.text(opening, 128) || !openingId.test(opening) ||
      !this.text(source, 1024) || !this.text(transcript, 1024) || !this.validLimitations(limitations) ||
      !this.strings(spans, 1024) || !spans.length || new Set(spans).size !== spans.length ||
      !this.text(html, maximumBytes)
    ) throw new ReadingFailure();
    return { kind: "view", view: { opening, source, transcript, limitations, spans, html } };
  }

  async preview(opening: string, form: FormData): Promise<TransportResult<PreviewView>> {
    // Native form order is document order, independent of checkbox click order.
    const result = await this.post("preview", {
      opening,
      positions: form.getAll("position").map(Number),
      section: form.get("section"),
      title: form.get("title"),
      draft: form.get("draft"),
      pages: form.get("pages"),
      coverage: form.get("coverage"),
    });
    if (result.kind === "closed") return result;
    const { view } = result;
    if (
      Object.keys(view).length !== 3 || view.opening !== opening ||
      !this.text(view.filename, 128) || !basename.test(view.filename) || !this.text(view.html, maximumBytes)
    ) throw new ReadingFailure();
    return { kind: "view", view: { filename: view.filename, html: view.html } };
  }
}

const transport = new ReadingTransport();

// Keep the existing view-or-rejection contract only at the consumer boundary.
export async function openReading(): Promise<ReadingView> {
  const result = await transport.open();
  if (result.kind === "closed") throw new ReadingFailure(result.disposition, 200);
  return result.view;
}

export async function previewReading(opening: string, form: FormData): Promise<PreviewView> {
  const result = await transport.preview(opening, form);
  if (result.kind === "closed") throw new ReadingFailure(result.disposition, 200);
  return result.view;
}
