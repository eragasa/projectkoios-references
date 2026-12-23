import { afterEach, expect, test, vi } from "vitest";
import { loadBindingChoices } from "../src/projectkoios/references/console/processing-transport.js";

afterEach(() => vi.unstubAllGlobals());

test("decodes exact binding choices without exposing unused fields", async () => {
  const binding = `reference-document-binding:sha256:${"1".repeat(64)}`;
  const fetch = vi.fn().mockResolvedValue(Response.json([
    { binding_id: binding, citekey: "Fixture", title: "A title", extra: "ignored" },
  ]));
  vi.stubGlobal("fetch", fetch);
  const { signal } = new AbortController();
  await expect(loadBindingChoices(signal)).resolves.toEqual([
    { bindingId: binding, label: "Fixture — A title" },
  ]);
  expect(fetch).toHaveBeenCalledWith("/api/reader/bindings", { signal, cache: "no-store" });
});

test("rejects a filename substituted for a binding identity", async () => {
  vi.stubGlobal("fetch", vi.fn().mockResolvedValue(Response.json([
    { binding_id: "Fixture.pdf", citekey: "Fixture", title: null },
  ])));
  await expect(loadBindingChoices(new AbortController().signal)).rejects.toThrow("Invalid binding response");
});
