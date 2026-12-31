/** Keyboard access to the reading console's two opaque documents, not an HTTP or AT acceptance test. */
import { resolve } from "node:path";
import { expect, test, type Locator, type Page } from "@playwright/test";

const origin = "http://127.0.0.1:18472";
const web = resolve(import.meta.dirname, "../../apps/reference-console/dist/web");
const opening = `reference-transcript-open-result:sha256:${"a".repeat(64)}`;
const headers = {
  "content-security-policy": "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; frame-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'",
  "referrer-policy": "no-referrer",
};

test.use({ serviceWorkers: "block", deviceScaleFactor: 1 });

function passages(label: string) {
  return "<!doctype html><article>" + Array.from({ length: 100 }, (_, index) =>
    `<p>${label} ${index + 1}: synthetic passage.</p>`).join("") + "</article>";
}

async function prepareDraft(page: Page) {
  // Only the transport is simulated. No scripts, links or tab stops in the frames.
  const requests: string[] = [];
  await page.route("**/*", async (route) => {
    const request = route.request();
    const url = new URL(request.url());
    const path = url.pathname;
    if (url.origin === origin && !url.search) {
      if (request.method() === "GET" && (path === "/reading" || /^\/assets\/index-[\w-]+\.(js|css)$/.test(path))) {
        return route.fulfill({ headers, path: web + (path === "/reading" ? "/index.html" : path) });
      }
      if (request.method() === "POST") {
        requests.push(path);
        if (path === "/api/reading/open") return route.fulfill({ headers, json: {
          disposition: "available", complete: false, opening, source: "source:fixture", transcript: "transcript:fixture",
          limitations: ["Synthetic only"], spans: ["span:z", "span:m", "span:a"], html: passages("Source"),
        } });
        if (path === "/api/reading/preview") return route.fulfill({ headers, json: {
          opening, filename: "Demo_notes.01.md", html: passages("Preview"),
        } });
      }
    }
    requests.push(`unexpected ${request.url()}`);
    return route.abort();
  });
  await page.goto(`${origin}/reading`);
  await expect(page.getByRole("button", { name: "Open transcript" })).toBeVisible();
  await page.keyboard.press("Tab");
  await page.keyboard.press("Enter");
  await expect(page.getByRole("heading", { name: /Source transcript/ })).toBeFocused();
  await page.keyboard.press("Tab");
  await expect(page.getByLabel("1. span:z")).toBeFocused();
  await page.keyboard.press("Space");
  await page.keyboard.press("Tab");
  await page.keyboard.press("Tab");
  await page.keyboard.press("Space");
  for (const value of ["1", "1-3", "First and last", "Example", "Draft ABC"]) {
    await page.keyboard.press("Tab");
    await page.keyboard.type(value);
  }
  await page.keyboard.press("Shift+ArrowLeft");
  await page.keyboard.press("Shift+ArrowLeft");
  await page.keyboard.press("Shift+ArrowLeft");
  await expectRetainedDraft(page);
  await page.keyboard.press("Tab");
  await expect(page.getByRole("button", { name: "Preview note" })).toBeFocused();
  return requests;
}

async function expectRetainedDraft(page: Page) {
  const field = page.getByLabel("Draft text");
  await expect(field).toBeFocused();
  await expect(field).toHaveValue("Draft ABC");
  expect(await field.evaluate((element: HTMLTextAreaElement) => [element.selectionStart, element.selectionEnd])).toEqual([6, 9]);
  await expect(page.getByLabel("1. span:z")).toBeChecked();
  await expect(page.getByLabel("2. span:m")).not.toBeChecked();
  await expect(page.getByLabel("3. span:a")).toBeChecked();
}

async function readWithKeys(page: Page, button: Locator, frame: Locator) {
  await expect(button).toBeFocused();
  await expect(button).toHaveAccessibleDescription(/Page Down.*Shift\+Tab/);
  await page.keyboard.press("Enter");
  await expect(frame).toBeFocused();
  await expect(frame).toHaveAttribute("sandbox", "");
  await expect(frame).toHaveAttribute("referrerpolicy", "no-referrer");
  await expect(frame).toBeInViewport({ ratio: 1 });
  const bounds = await frame.boundingBox();
  if (!bounds) throw new Error("Reading frame missing");
  const y = await page.evaluate(() => scrollY);
  // Compare the same interior pixels, excluding borders, scrollbars and host
  // controls. Require a stable different passage, then the exact start again.
  const clip = { x: Math.ceil(bounds.x) + 12, y: Math.ceil(bounds.y) + 24, width: 180, height: 120 };
  const crop = () => page.screenshot({ clip });
  const start = await crop();
  await page.keyboard.press("PageDown");
  let previous = start;
  await expect.poll(async () => {
    const current = await crop();
    const changed = current.equals(previous) && !current.equals(start);
    previous = current;
    return changed;
  }).toBe(true);
  expect(await frame.boundingBox()).toEqual(bounds);
  expect(await page.evaluate(() => scrollY)).toBe(y);
  await test.info().attach("opening-passage", { body: start, contentType: "image/png" });
  await test.info().attach("next-passage", { body: previous, contentType: "image/png" });
  // Returning to the host and explicitly re-entering must not reload the document.
  await page.keyboard.press("Shift+Tab");
  await expect(button).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(frame).toBeFocused();
  expect(await frame.boundingBox()).toEqual(bounds);
  expect((await crop()).equals(previous)).toBe(true);
  await page.keyboard.press("Home");
  await expect.poll(async () => (await crop()).equals(start)).toBe(true);
  await expect(frame).toBeFocused();
  await page.keyboard.press("Shift+Tab");
  await expect(button).toBeFocused();
}

for (const viewport of [
  { width: 390, height: 844, label: "stacked phone" },
  { width: 844, height: 390, label: "short landscape" },
  { width: 1024, height: 600, label: "short split" },
  { width: 1440, height: 900, label: "desktop" },
]) {
  test(`reading workspace: ${viewport.label} keyboard reader scrolls the focused source and returns to the selected draft`, async ({ page }) => {
    await page.setViewportSize({ width: viewport.width, height: viewport.height });
    const requests = await prepareDraft(page);
    await page.keyboard.press("Tab");
    await expect(page.getByRole("button", { name: "Return to source" })).toBeFocused();
    await page.keyboard.press("Enter");
    await page.keyboard.press("Shift+Tab");
    await page.keyboard.press("Shift+Tab");
    const toggle = page.getByRole("button", { name: "Focus on source" });
    await expect(toggle).toBeFocused();
    const frame = page.getByTitle("Rendered transcript");
    const original = await frame.elementHandle();
    await page.keyboard.press("Enter");
    await expect(page.getByLabel("Draft text")).toBeHidden();
    await page.keyboard.press("Tab");
    await expect(page.getByRole("button", { name: "Return to draft" })).toBeFocused();
    await page.keyboard.press("Tab");
    const enter = page.getByRole("button", { name: "Read transcript" });
    await readWithKeys(page, enter, frame);
    await expect(enter).toHaveAccessibleDescription(/Escape/);
    await page.keyboard.press("Escape");
    await expect(toggle).toBeFocused();
    await page.keyboard.press("Tab");
    await page.keyboard.press("Enter");
    await expectRetainedDraft(page);
    expect(await original.evaluate((element) => element === document.querySelector("iframe"))).toBe(true);
    expect(requests).toEqual(["/api/reading/open"]);
  });

  test(`reading workspace: ${viewport.label} keyboard reader scrolls the preview and returns to the selected draft`, async ({ page }) => {
    await page.setViewportSize({ width: viewport.width, height: viewport.height });
    const requests = await prepareDraft(page);
    await page.keyboard.press("Enter");
    const frame = page.getByTitle("Rendered note preview");
    await expect(frame).toBeAttached();
    await page.keyboard.press("Tab");
    await expect(page.getByRole("button", { name: "Return to source" })).toBeFocused();
    await page.keyboard.press("Tab");
    await page.keyboard.press("Tab");
    await readWithKeys(page, page.getByRole("button", { name: "Read preview" }), frame);
    await page.keyboard.press("Shift+Tab");
    await expect(page.getByRole("button", { name: "Back to draft" })).toBeFocused();
    await page.keyboard.press("Enter");
    await expectRetainedDraft(page);
    expect(requests).toEqual(["/api/reading/open", "/api/reading/preview"]);
  });
}
