import { act, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, expect, test, vi } from "vitest";

import { IngestionActivity } from "../../src/web/IngestionActivity.js";

const bindingId = `reference-document-binding:sha256:${"1".repeat(64)}`;

class FakeEventSource extends EventTarget {
  static latest: FakeEventSource | undefined;
  readonly close = vi.fn();
  onerror: (() => void) | null = null;

  constructor(readonly url: string) {
    super();
    FakeEventSource.latest = this;
  }
}

afterEach(() => vi.unstubAllGlobals());

test("shows checked earlier stages after equation detection fails and closes the subscription", async () => {
  const fetch = vi.fn().mockResolvedValue(new Response(JSON.stringify([
    { binding_id: bindingId, citekey: "Example2026", title: null },
  ])));
  vi.stubGlobal("fetch", fetch);
  vi.stubGlobal("EventSource", FakeEventSource);
  const user = userEvent.setup();
  const view = render(<IngestionActivity />);
  await user.selectOptions(await screen.findByRole("combobox", { name: "Reference" }), bindingId);
  const stream = FakeEventSource.latest;
  if (!stream) throw new Error("Expected a processing subscription");
  expect(stream.url).toBe(`/api/reader/bindings/${encodeURIComponent(bindingId)}/processing/events`);

  act(() => {
    stream.dispatchEvent(new MessageEvent("snapshot", { data: JSON.stringify({
      binding_id: bindingId, revision: 5, updated_at: "2026-01-19T12:00:00+00:00",
      state: "failed", stage: "equations", extracted_pages: 3, layout_pages: 3,
      ambiguous_pages: 2, equation_candidates: null,
    }) }));
  });
  const status = screen.getByRole("status");
  expect(status).toHaveTextContent("Failed: Detecting equation candidates");
  expect(status).toHaveTextContent("3 pages extracted");
  expect(status).toHaveTextContent("Layout checked on 3 pages; 2 ambiguous");
  expect(status).toHaveTextContent("not a clean transcript");
  expect(fetch).toHaveBeenCalledTimes(1);
  view.unmount();
  expect(stream.close).toHaveBeenCalledTimes(1);
});
