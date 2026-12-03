import type {
  DecisionRequest,
  DecisionResponse,
  ReviewView,
} from "./contracts";

interface ErrorResponse {
  readonly error?: unknown;
}

export async function loadReview(): Promise<ReviewView> {
  const response = await fetch("/api/review", { cache: "no-store" });
  if (!response.ok) {
    throw new Error("Unable to load the private review packet.");
  }
  return (await response.json()) as ReviewView;
}

export async function appendDecision(
  request: DecisionRequest,
): Promise<DecisionResponse> {
  const response = await fetch("/api/decisions", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(request),
  });
  const value = (await response.json()) as DecisionResponse & ErrorResponse;
  if (!response.ok) {
    throw new Error(
      typeof value.error === "string" ? value.error : "invalid_decision",
    );
  }
  return value;
}
