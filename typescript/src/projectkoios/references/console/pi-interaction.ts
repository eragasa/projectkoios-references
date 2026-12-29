import { MAX_PASSAGE_LENGTH, MAX_SOURCE_REVISION_LENGTH, type SelectedPassage } from "./passage-selection.js";
import { EXACT_BINDING_ID } from "./reader-binding.js";

export type { SelectedPassage } from "./passage-selection.js";

const piConfigurationPath = "/api/pi";
const piRequestsPath = "/api/pi/requests";
const acceptedRequest = /^pi-request:[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$/;

export interface PiConfiguration {
  readonly available: boolean;
  readonly modelLabel: string | null;
  readonly privateSourceTextAllowed: boolean;
}

export interface PiInteractionRequest {
  readonly question: string;
  readonly selectedPassage: SelectedPassage;
  readonly sharePrivateSourceText: true;
}

export interface PiInteractionAccepted {
  readonly requestId: string;
  readonly state: "accepted";
}

export interface PiInteractionStatus {
  readonly requestId: string;
  readonly state: "accepted" | "running" | "complete" | "failed";
  readonly response: string | null;
}

export interface PiInteractionClient {
  loadConfiguration(signal: AbortSignal): Promise<PiConfiguration>;
  submit(request: PiInteractionRequest): Promise<PiInteractionAccepted>;
  loadStatus(
    requestId: string,
    signal: AbortSignal,
  ): Promise<PiInteractionStatus>;
}

function record(value: unknown): Record<string, unknown> {
  if (typeof value !== "object" || value === null || Array.isArray(value)) {
    throw new Error("Expected a Pi interaction record");
  }
  return value as Record<string, unknown>;
}

function decodeConfiguration(value: unknown): PiConfiguration {
  const data = record(value);
  if (
    typeof data.available !== "boolean" ||
    (data.model_label !== null && typeof data.model_label !== "string") ||
    typeof data.private_source_text_allowed !== "boolean"
  ) {
    throw new Error("Invalid Pi configuration response");
  }
  if (!data.available && (data.model_label !== null || data.private_source_text_allowed)) {
    throw new Error("Invalid unavailable Pi configuration");
  }
  return {
    available: data.available,
    modelLabel: data.model_label,
    privateSourceTextAllowed: data.private_source_text_allowed,
  };
}

function decodeAccepted(value: unknown): PiInteractionAccepted {
  const data = record(value);
  if (
    data.state !== "accepted" ||
    typeof data.request_id !== "string" ||
    !acceptedRequest.test(data.request_id)
  ) {
    throw new Error("Invalid Pi acceptance response");
  }
  return { requestId: data.request_id, state: "accepted" };
}

function decodeStatus(value: unknown): PiInteractionStatus {
  const data = record(value);
  if (
    typeof data.request_id !== "string" ||
    !acceptedRequest.test(data.request_id) ||
    (data.state !== "accepted" &&
      data.state !== "running" &&
      data.state !== "complete" &&
      data.state !== "failed") ||
    (data.response !== null && typeof data.response !== "string")
  ) {
    throw new Error("Invalid Pi status response");
  }
  if (
    (data.state === "complete" &&
      (typeof data.response !== "string" ||
        data.response.length < 1 ||
        data.response.length > 50_000 ||
        !exactUtf8(data.response))) ||
    (data.state !== "complete" && data.response !== null)
  ) {
    throw new Error("Invalid Pi status lifecycle");
  }
  return {
    requestId: data.request_id,
    state: data.state,
    response: data.response,
  };
}

function exactUtf8(value: string): boolean {
  return new TextDecoder("utf-8", { fatal: true, ignoreBOM: true }).decode(new TextEncoder().encode(value)) === value;
}

function validateRequest(request: PiInteractionRequest): void {
  const { question, selectedPassage } = request;
  if (
    request.sharePrivateSourceText !== true ||
    !EXACT_BINDING_ID.test(selectedPassage.bindingId) ||
    selectedPassage.sourceRevision.length < 1 ||
    selectedPassage.sourceRevision.length > MAX_SOURCE_REVISION_LENGTH ||
    selectedPassage.passage.length < 1 ||
    selectedPassage.passage.length > MAX_PASSAGE_LENGTH ||
    question.length < 1 ||
    question.length > 4_000 ||
    !exactUtf8(selectedPassage.sourceRevision) ||
    !exactUtf8(selectedPassage.passage) ||
    !exactUtf8(question)
  ) {
    throw new Error("Invalid Pi interaction request");
  }
}

export class HttpPiInteractionClient implements PiInteractionClient {
  async loadConfiguration(signal: AbortSignal): Promise<PiConfiguration> {
    const response = await fetch(piConfigurationPath, {
      signal,
      cache: "no-store",
    });
    if (!response.ok) throw new Error("Pi configuration unavailable");
    return decodeConfiguration(await response.json());
  }

  async loadStatus(
    requestId: string,
    signal: AbortSignal,
  ): Promise<PiInteractionStatus> {
    if (!acceptedRequest.test(requestId)) {
      throw new Error("Invalid Pi request ID");
    }
    const response = await fetch(`${piRequestsPath}/${encodeURIComponent(requestId)}`, {
      signal,
      cache: "no-store",
    });
    if (!response.ok) throw new Error("Pi request status unavailable");
    const status = decodeStatus(await response.json());
    if (status.requestId !== requestId) {
      throw new Error("Mismatched Pi request status");
    }
    return status;
  }

  async submit(request: PiInteractionRequest): Promise<PiInteractionAccepted> {
    validateRequest(request);
    const response = await fetch(piRequestsPath, {
      method: "POST",
      cache: "no-store",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        binding_id: request.selectedPassage.bindingId,
        source_revision: request.selectedPassage.sourceRevision,
        passage: request.selectedPassage.passage,
        question: request.question,
        share_private_source_text: true,
      }),
    });
    if (!response.ok) throw new Error("Pi request unavailable");
    return decodeAccepted(await response.json());
  }
}

