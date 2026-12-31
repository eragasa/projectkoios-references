import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, expect, test, vi } from "vitest";

import { ReadingWorkspace } from "../../src/web/ReadingWorkspace.js";

const opening = `reference-transcript-open-result:sha256:${"a".repeat(64)}`;
const view = {
  disposition: "available", opening, source: "source:s", transcript: "transcript:t",
  complete: false, spans: ["span:z", "span:m", "span:a"], limitations: ["Missing a page"],
  html: "<article>Observed</article>",
} as const;

function json(data: unknown, status = 200): Response {
  return new Response(JSON.stringify(data), { status, headers: { "Content-Type": "application/json" } });
}

async function submitDraft(response: Response | Promise<Response>, keyboard = false) {
  const user = userEvent.setup();
  const fetch = vi.fn().mockResolvedValueOnce(json(view)).mockResolvedValueOnce(response);
  vi.stubGlobal("fetch", fetch);
  render(<ReadingWorkspace />);
  await user.click(screen.getByRole("button", { name: "Open transcript" }));
  expect(await screen.findByTitle("Rendered transcript")).toHaveAttribute("sandbox", "");
  await user.click(screen.getByLabelText("3. span:a"));
  await user.click(screen.getByLabelText("1. span:z"));
  await user.type(screen.getByLabelText(/Printed section/), "2");
  await user.type(screen.getByLabelText("Pages read (as entered)"), "1");
  await user.type(screen.getByLabelText("Coverage of selected spans (as entered)"), "A C");
  await user.type(screen.getByLabelText("Note title"), "Test");
  await user.type(screen.getByLabelText("Draft text"), "Draft");
  const preview = screen.getByRole("button", { name: "Preview note" });
  if (keyboard) {
    await user.tab();
    expect(preview).toHaveFocus();
    await user.keyboard("{Enter}");
  } else {
    await user.click(preview);
  }
  expect(fetch).toHaveBeenCalledTimes(2);
  return { user, fetch };
}

afterEach(() => vi.unstubAllGlobals());

test.each([
  ["absent subject", { disposition: "subject-unavailable" }, 200, "not available in the configured scope"],
  ["absent transcript", { disposition: "transcript-unavailable" }, 200, "No transcript is available"],
  ["unsupported evidence", { disposition: "unsupported-owner-evidence" }, 200, "not supported"],
  ["stale first opening", { disposition: "stale-correlation" }, 200, "does not match this opening"],
  ["unknown disposition", { disposition: "private diagnostic" }, 200, "Reading is unavailable"],
  ["inherited object key", { disposition: "constructor" }, 200, "Reading is unavailable"],
  ["extra closed field", { disposition: "subject-unavailable", detail: "private diagnostic" }, 200, "Reading is unavailable"],
  ["wrong status for absence", { disposition: "subject-unavailable" }, 503, "Reading is unavailable"],
  ["unknown diagnostic", { detail: "private diagnostic" }, 503, "Reading is unavailable"],
  ["completeness claim", { ...view, complete: true }, 200, "Reading is unavailable"],
  ["no limitations", { ...view, limitations: [] }, 200, "Reading is unavailable"],
  ["blank limitation", { ...view, limitations: [" \t\n"] }, 200, "Reading is unavailable"],
  ["blank among valid limitations", { ...view, limitations: ["First", "\u00a0"] }, 200, "Reading is unavailable"],
  ["owner whitespace", { ...view, limitations: ["\u0085"] }, 200, "Reading is unavailable"],
  ["separator-only limitation", { ...view, limitations: ["\u001c\u001f"] }, 200, "Reading is unavailable"],
  ["oversized limitation", { ...view, limitations: ["x".repeat(4097)] }, 200, "Reading is unavailable"],
  ["duplicate span", { ...view, spans: ["span:a", "span:a"] }, 200, "Reading is unavailable"],
  ["extra field", { ...view, unexpected: "private diagnostic" }, 200, "Reading is unavailable"],
] as const)("withholds the reading view for %s", async (_case, body, status, message) => {
  const user = userEvent.setup();
  const fetch = vi.fn().mockResolvedValueOnce(json(body, status));
  vi.stubGlobal("fetch", fetch);
  render(<ReadingWorkspace />);
  expect(fetch).not.toHaveBeenCalled();
  await user.click(screen.getByRole("button", { name: "Open transcript" }));
  expect(await screen.findByRole("alert")).toHaveTextContent(message);
  expect(fetch).toHaveBeenCalledTimes(1);
  expect(screen.queryByText(/private diagnostic/)).not.toBeInTheDocument();
  expect(screen.queryByTitle("Rendered transcript")).not.toBeInTheDocument();
  expect(screen.queryByLabelText("Draft text")).not.toBeInTheDocument();
});

test("preserves a nonblank limitation at the 4096-code-point boundary", async () => {
  const user = userEvent.setup();
  const reason = ` ${"\u{1F4D6}".repeat(4094)} `;
  const fetch = vi.fn().mockResolvedValueOnce(json({ ...view, limitations: [reason] }));
  vi.stubGlobal("fetch", fetch);
  render(<ReadingWorkspace />);
  await user.click(screen.getByRole("button", { name: "Open transcript" }));
  expect((await screen.findByRole("listitem")).textContent).toBe(reason);
  expect(fetch).toHaveBeenCalledTimes(1);
});

test.each([
  ["changed opening", { detail: "stale-correlation" }, 409, "does not match this opening"],
  ["unavailable transcript", { disposition: "transcript-unavailable" }, 200, "No transcript is available"],
  ["substituted response", { opening: "other", filename: "Demo_notes.02.md", html: "other" }, 200, "Reading is unavailable"],
  ["unknown diagnostic", { detail: "private diagnostic" }, 503, "Reading is unavailable"],
  ["wrong status for editable error", { detail: "invalid-request" }, 503, "Reading is unavailable"],
  ["wrong status for size error", { detail: "request-too-large" }, 422, "Reading is unavailable"],
  ["oversized presentation", { detail: "projection-too-large" }, 413, "exceeds the local display limit"],
  ["renderer failure", { detail: "reading-unavailable" }, 503, "Reading is unavailable"],
  ["unknown reopening disposition", { disposition: "private diagnostic" }, 200, "Reading is unavailable"],
  ["malformed rejection", { detail: "invalid-request", extra: true }, 422, "Reading is unavailable"],
] as const)("clears the opening and draft on %s", async (_case, body, status, message) => {
  const { fetch } = await submitDraft(json(body, status));
  expect(await screen.findByRole("alert")).toHaveTextContent(message);
  expect(fetch).toHaveBeenCalledTimes(2);
  expect(screen.queryByText(/private diagnostic/)).not.toBeInTheDocument();
  expect(screen.queryByTitle("Rendered transcript")).not.toBeInTheDocument();
  expect(screen.queryByTitle("Rendered note preview")).not.toBeInTheDocument();
  expect(screen.queryByLabelText("Draft text")).not.toBeInTheDocument();
});

test.each([
  ["invalid-request", 422, "Check the section"],
  ["request-too-large", 413, "exceeds the local request limit"],
] as const)("keeps the draft editable on %s without retrying", async (detail, status, message) => {
  const { user, fetch } = await submitDraft(json({ detail }, status));
  const alert = await screen.findByRole("alert");
  const preview = screen.getByRole("button", { name: "Preview note" });
  expect(alert).toHaveTextContent(message);
  expect(preview.closest("form")).toContainElement(alert);
  expect(preview).toHaveFocus();
  expect(screen.getByLabelText("Draft text")).toHaveValue("Draft");
  expect(screen.getByLabelText("1. span:z")).toBeChecked();
  expect(screen.getByLabelText("3. span:a")).toBeChecked();
  await user.type(screen.getByLabelText("Draft text"), " edit");
  expect(screen.queryByRole("alert")).not.toBeInTheDocument();
  await user.click(screen.getByRole("button", { name: "Close and clear draft" }));
  expect(screen.queryByLabelText("Draft text")).not.toBeInTheDocument();
  expect(fetch).toHaveBeenCalledTimes(2);
});

for (const [detail, status] of [["invalid-request", 422], ["request-too-large", 413]] as const) {
  test.each([
    ["pointer submit", false, "stay"],
    ["keyboard submit", true, "stay"],
    ["transcript focus", false, "source"],
    ["pointer on source heading", false, "heading"],
    ["keyboard page navigation", true, "page"],
  ] as const)(`delayed ${status} respects %s`, async (_case, keyboard, move) => {
    let release!: (response: Response) => void;
    const pending = new Promise<Response>((resolve) => { release = resolve; });
    const { user, fetch } = await submitDraft(pending, keyboard);
    const preview = screen.getByRole("button", { name: "Preview note" });
    expect(preview).toBeDisabled();
    // Don't insert and remove a status row above someone reading the transcript.
    expect(preview.parentElement).toContainElement(screen.getByRole("status"));
    const scroll = vi.fn();
    Object.defineProperty(preview.parentElement, "scrollIntoView", { value: scroll });
    const transcript = screen.getByTitle("Rendered transcript");
    if (move === "source") transcript.focus();
    if (move === "heading") await user.click(screen.getByRole("heading", { name: /Source transcript/ }));
    if (move === "page") await user.keyboard("{PageUp}");
    const previous = document.activeElement;

    release(json({ detail }, status));
    const alert = await screen.findByRole("alert");
    expect(preview.closest("form")).toContainElement(alert);
    expect(preview).toBeEnabled();
    expect(screen.queryByRole("status")).not.toBeInTheDocument();
    if (move === "stay") {
      expect(preview).toHaveFocus();
      expect(scroll).toHaveBeenCalledExactlyOnceWith({ block: "nearest" });
    } else {
      expect(document.activeElement).toBe(previous);
      expect(scroll).not.toHaveBeenCalled();
    }
    expect(screen.getByLabelText("Draft text")).toHaveValue("Draft");
    expect(screen.getByLabelText("1. span:z")).toBeChecked();
    expect(screen.getByLabelText("3. span:a")).toBeChecked();
    expect(fetch).toHaveBeenCalledTimes(2);

    // A previous decision to read elsewhere must not suppress the next rejection.
    await user.type(screen.getByLabelText("Draft text"), " edit");
    expect(screen.queryByRole("alert")).not.toBeInTheDocument();
    fetch.mockResolvedValueOnce(json({ detail }, status));
    await user.click(preview);
    expect(await screen.findByRole("alert")).toBeVisible();
    expect(preview).toHaveFocus();
    expect(scroll).toHaveBeenCalledTimes(move === "stay" ? 2 : 1);
    expect(fetch).toHaveBeenCalledTimes(3);
  });
}

test("a rejected opening fetch exposes no transcript or private error and does not retry", async () => {
  const user = userEvent.setup();
  const fetch = vi.fn().mockRejectedValueOnce(new TypeError("private diagnostic"));
  vi.stubGlobal("fetch", fetch);
  render(<ReadingWorkspace />);
  await user.click(screen.getByRole("button", { name: "Open transcript" }));
  expect(await screen.findByRole("alert")).toHaveTextContent("Reading is unavailable");
  expect(screen.queryByText(/private diagnostic/)).not.toBeInTheDocument();
  expect(screen.queryByTitle("Rendered transcript")).not.toBeInTheDocument();
  expect(screen.queryByLabelText("Draft text")).not.toBeInTheDocument();
  expect(fetch).toHaveBeenCalledTimes(1);
});

test("a rejected preview fetch clears a previously displayed note, opening and draft", async () => {
  const { user, fetch } = await submitDraft(json({ opening, filename: "Demo_notes.02.md", html: "<article>Draft</article>" }));
  expect(await screen.findByTitle("Rendered note preview")).toBeVisible();
  fetch.mockRejectedValueOnce(new TypeError("private diagnostic"));
  await user.click(screen.getByRole("button", { name: "Preview note" }));
  expect(await screen.findByRole("alert")).toHaveTextContent("Reading is unavailable");
  expect(screen.queryByText(/private diagnostic/)).not.toBeInTheDocument();
  expect(screen.queryByTitle("Rendered transcript")).not.toBeInTheDocument();
  expect(screen.queryByTitle("Rendered note preview")).not.toBeInTheDocument();
  expect(screen.queryByLabelText("Draft text")).not.toBeInTheDocument();
  expect(screen.getByRole("button", { name: "Open transcript" })).toBeEnabled();
  expect(fetch).toHaveBeenCalledTimes(3);
});

test("an edit invalidates a matching unwritten preview", async () => {
  const { user } = await submitDraft(json({ opening, filename: "Demo_notes.02.md", html: "<article>Draft</article>" }));
  expect(await screen.findByTitle("Rendered note preview")).toHaveAttribute("sandbox", "");
  expect(screen.getByText(/labels are formatted automatically/)).toBeVisible();
  await user.click(screen.getByLabelText("3. span:a"));
  expect(screen.queryByTitle("Rendered note preview")).not.toBeInTheDocument();
  expect(screen.getByLabelText("Draft text")).toHaveValue("Draft");
});

test("the source heading leads directly to spans and back to the writing shortcut", async () => {
  const user = userEvent.setup();
  vi.stubGlobal("fetch", vi.fn().mockResolvedValueOnce(json(view)));
  render(<ReadingWorkspace />);
  await user.tab();
  await user.keyboard("{Enter}");
  expect(await screen.findByRole("heading", { name: /Source transcript/ })).toHaveFocus();
  await user.tab();
  expect(screen.getByLabelText("1. span:z")).toHaveFocus();
  await user.tab({ shift: true });
  expect(screen.getByRole("button", { name: "Write draft" })).toHaveFocus();
  await user.keyboard("{Enter}");
  expect(screen.getByLabelText("Draft text")).toHaveFocus();
});

test("returning from focused reading keeps the mounted source, draft and text selection", async () => {
  const user = userEvent.setup();
  const fetch = vi.fn().mockResolvedValueOnce(json(view));
  vi.stubGlobal("fetch", fetch);
  render(<ReadingWorkspace />);
  await user.click(screen.getByRole("button", { name: "Open transcript" }));
  const frame = await screen.findByTitle("Rendered transcript");
  const draft = screen.getByRole<HTMLTextAreaElement>("textbox", { name: "Draft text" });
  await user.click(screen.getByLabelText("3. span:a"));
  await user.type(draft, "Invented excerpt");
  draft.setSelectionRange(2, 7);
  await user.click(screen.getByRole("button", { name: "Return to source" }));
  expect(screen.getByRole("heading", { name: /Source transcript/ })).toHaveFocus();
  await user.click(screen.getByRole("button", { name: "Focus on source" }));
  expect(draft).not.toBeVisible();
  await user.click(screen.getByRole("button", { name: "Return to draft" }));
  expect(draft).toHaveFocus();
  expect(draft).toHaveValue("Invented excerpt");
  expect([draft.selectionStart, draft.selectionEnd]).toEqual([2, 7]);
  expect(screen.getByTitle("Rendered transcript")).toBe(frame);
  expect(screen.getByLabelText("3. span:a")).toBeChecked();
  expect(fetch).toHaveBeenCalledTimes(1);
});

test.each([["invalid-request", 422], ["request-too-large", 413]] as const)(
  "focused reading defers %s until the reader explicitly returns", async (detail, status) => {
    let release!: (response: Response) => void;
    const { user, fetch } = await submitDraft(new Promise<Response>((resolve) => { release = resolve; }));
    const button = screen.getByRole("button", { name: "Preview note" });
    const scroll = vi.fn();
    Object.defineProperty(button.parentElement, "scrollIntoView", { value: scroll });
    await user.click(screen.getByRole("button", { name: "Focus on source" }));
    expect(screen.getByRole("button", { name: "Return to draft" })).toBeDisabled();
    release(json({ detail }, status));
    expect(await screen.findByText("Check your draft after exiting focus.")).toBeVisible();
    expect(screen.getByRole("button", { name: "Exit focus" })).toHaveFocus();
    expect(scroll).not.toHaveBeenCalled();
    await user.keyboard("{Escape}");
    expect(screen.getByRole("button", { name: "Focus on source" })).toHaveFocus();
    expect(screen.getByRole("alert")).toBeVisible();
    expect(screen.getByLabelText("Draft text")).toHaveValue("Draft");
    expect(screen.getByLabelText("3. span:a")).toBeChecked();
    expect(fetch).toHaveBeenCalledTimes(2);
  },
);
