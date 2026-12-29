import { afterEach, expect, test, vi } from "vitest";

import { loadSavedPage } from "../src/projectkoios/references/console/saved-page.js";

const binding = `reference-document-binding:sha256:${"a".repeat(64)}`;
const page = {
  binding_id: binding,
  page_number: 2,
  printed_page_label: null,
  source_revision: "manifest:fixture",
  text: "\ufeffFirst line.\r\nSecond line.  ",
  layout: null,
};

afterEach(() => vi.unstubAllGlobals());

test("returns exact native text for the requested binding and physical page", async () => {
  const request = vi.fn().mockResolvedValue(new Response(JSON.stringify(page)));
  vi.stubGlobal("fetch", request);
  const { signal } = new AbortController();

  expect(await loadSavedPage(binding, 2, signal)).toEqual({
    bindingId: binding,
    pageNumber: 2,
    printedPageLabel: null,
    sourceRevision: "manifest:fixture",
    text: "\ufeffFirst line.\r\nSecond line.  ",
    layout: null,
  });
  expect(request).toHaveBeenCalledWith(
    `/api/reader/bindings/${encodeURIComponent(binding)}/pages/2`,
    { cache: "no-store", signal },
  );
});

test("does not mistake a valid blank page for missing text", async () => {
  vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response(JSON.stringify({ ...page, text: "" }))));
  expect(await loadSavedPage(binding, 2, new AbortController().signal)).toHaveProperty("text", "");
});

test("rejects a response for the wrong page even if its text is valid", async () => {
  vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response(JSON.stringify(page))));
  await expect(loadSavedPage(binding, 3, new AbortController().signal)).rejects.toThrow("Mismatched saved-page response");
});

test("does not surface arbitrary error diagnostics in the reader", async () => {
  vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response(JSON.stringify({ detail: "/local/private.pdf" }), { status: 502 })));
  await expect(loadSavedPage(binding, 2, new AbortController().signal)).rejects.toThrow("saved_page_unavailable");
});
