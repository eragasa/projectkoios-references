const bindingsPath = "/api/reader/bindings";
const exactBinding = /^reference-document-binding:sha256:[0-9a-f]{64}$/;

export interface BindingChoice {
  readonly bindingId: string;
  readonly label: string;
}

export interface ProcessingStatus {
  readonly state: "not_started" | "running" | "complete" | "failed";
  readonly stage: "verifying_source" | "extracting" | "layout" | "equations" | "complete" | null;
  readonly updatedAt: string | null;
  readonly extractedPages: number | null;
  readonly layoutPages: number | null;
  readonly ambiguousPages: number | null;
  readonly equationCandidates: number | null;
}

function record(value: unknown): Record<string, unknown> {
  if (typeof value !== "object" || value === null || Array.isArray(value)) {
    throw new Error("Expected a console record");
  }
  return value as Record<string, unknown>;
}

function count(value: unknown): number | null {
  if (value === null) return null;
  if (typeof value !== "number" || !Number.isSafeInteger(value) || value < 0) {
    throw new Error("Invalid checked count");
  }
  return value;
}

export async function loadBindingChoices(signal: AbortSignal): Promise<readonly BindingChoice[]> {
  const response = await fetch(bindingsPath, { signal, cache: "no-store" });
  if (!response.ok) throw new Error("Collection unavailable");
  const data: unknown = await response.json();
  if (!Array.isArray(data)) throw new Error("Invalid collection response");
  return data.map((value: unknown) => {
    const { binding_id, citekey, title } = record(value);
    if (typeof binding_id !== "string" || !exactBinding.test(binding_id) ||
        typeof citekey !== "string" || (title !== null && typeof title !== "string")) {
      throw new Error("Invalid binding response");
    }
    return { bindingId: binding_id, label: title ? `${citekey} — ${title}` : citekey };
  });
}

function decodeSnapshot(data: unknown, bindingId: string): ProcessingStatus {
  const value = record(data);
  const { state, stage, updated_at, revision } = value;
  if (value.binding_id !== bindingId || count(revision) === null ||
      (state !== "not_started" && state !== "running" && state !== "complete" && state !== "failed") ||
      (stage !== null && stage !== "verifying_source" && stage !== "extracting" &&
       stage !== "layout" && stage !== "equations" && stage !== "complete") ||
      (updated_at !== null && (typeof updated_at !== "string" || !Number.isFinite(Date.parse(updated_at))))) {
    throw new Error("Invalid processing response");
  }
  return {
    state, stage, updatedAt: updated_at,
    extractedPages: count(value.extracted_pages), layoutPages: count(value.layout_pages),
    ambiguousPages: count(value.ambiguous_pages), equationCandidates: count(value.equation_candidates),
  };
}

export function followProcessing(
  bindingId: string,
  receive: (status: ProcessingStatus | null) => void,
): () => void {
  if (!exactBinding.test(bindingId)) throw new Error("Expected an exact binding ID");
  const stream = new EventSource(`${bindingsPath}/${encodeURIComponent(bindingId)}/processing/events`);
  stream.addEventListener("snapshot", (event: MessageEvent<unknown>) => {
    try {
      if (typeof event.data !== "string") throw new Error("Invalid snapshot event");
      const data: unknown = JSON.parse(event.data);
      receive(decodeSnapshot(data, bindingId));
    } catch {
      receive(null);
    }
  });
  stream.onerror = () => receive(null);
  return () => stream.close();
}
