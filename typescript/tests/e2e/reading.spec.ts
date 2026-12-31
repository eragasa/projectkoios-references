import { spawn } from "node:child_process";
import path from "node:path";
import { expect, test } from "@playwright/test";

const root = path.resolve(import.meta.dirname, "../../..");

test("opens synthetic evidence and previews only the selected local draft", async ({ page }) => {
  const server = spawn(path.join(root, ".venv/bin/python"), [
    "-B", "python/apps/reference-console/tests/reading_fixture.py",
  ], { cwd: root });
  const finished = new Promise((resolve) => server.once("exit", resolve));
  let log = "";
  server.stderr.setEncoding("utf8").on("data", (chunk: string) => { log += chunk; });
  try {
    const listening = /Uvicorn running on (http:\/\/127\.0\.0\.1:\d+)/;
    await expect.poll(() => log).toMatch(listening);
    const origin = listening.exec(log)?.[1];
    if (!origin) throw new Error("No loopback listener");
    const posts: string[] = [];
    const outside: string[] = [];
    await page.route("**/*", async (route) => {
      const request = route.request();
      if (new URL(request.url()).origin !== origin) {
        outside.push(request.url());
        await route.abort();
        return;
      }
      if (request.method() === "POST") posts.push(request.url());
      await route.continue();
    });
    for (const path of ["/api/pi", "/api/reader/bindings", "/openapi.json"]) {
      const response = await page.request.get(`${origin}${path}`);
      expect(response.status()).toBe(404);
    }
    await page.goto(`${origin}/reading`);
    await expect(page.getByRole("heading", { name: "Reading workspace" })).toBeVisible();
    expect(posts).toEqual([]);
    await page.getByRole("button", { name: "Open transcript" }).click();
    await expect(page.getByRole("heading", { name: "Source transcript (incomplete)" })).toBeVisible();
    await expect(page.getByText("Source ID", { exact: true })).toBeVisible();
    await expect(page.getByText("Transcript ID", { exact: true })).toBeVisible();
    await expect(page.getByText("Only page 1 observed.")).toBeVisible();
    await expect(page.getByText("Equation <x> unresolved.")).toBeVisible();
    await expect(page.getByText("source:demo")).toBeVisible();
    await expect(page.getByText("transcript:demo")).toBeVisible();
    const transcript = page.frameLocator('iframe[title="Rendered transcript"]');
    await expect(transcript.locator("article")).toContainText("First <script>untrusted()</script>");
    await expect(transcript.locator("script")).toHaveCount(0);
    const preview = page.getByRole("button", { name: "Preview note" });
    await expect(preview).toBeDisabled();
    await page.getByLabel("3. span:a").check();
    await page.getByLabel("1. span:z").check();
    await page.getByLabel("Printed section").fill("2.9");
    await page.getByLabel("Pages read (as entered)").fill("2–4");
    await page.getByLabel("Coverage of selected spans (as entered)").fill("First and last");
    await page.getByLabel("Note title").fill("Fixture observation");
    const draft = "Literal <img src='https://invalid.example/x'> & text";
    await page.getByLabel("Draft text").fill(draft);
    const request = page.waitForRequest(`${origin}/api/reading/preview`);
    await preview.click();
    expect((await request).postDataJSON()).toEqual({
      opening: expect.stringMatching(/^reference-transcript-open-result:sha256:[a-f0-9]{64}$/),
      positions: [1, 3], section: "2.9", pages: "2–4", coverage: "First and last",
      title: "Fixture observation", draft,
    });
    await expect(page.getByRole("heading", { name: "Unwritten preview" })).toBeVisible();
    await expect(page.getByText(/Demo_notes\.02\.09\.md · Not saved/)).toBeVisible();
    await expect(page.getByText(/labels are formatted automatically/)).toBeVisible();
    const note = page.frameLocator('iframe[title="Rendered note preview"]');
    await expect(note.locator("article")).toContainText(draft);
    await expect(note.locator("article")).toContainText("Transcript coverage: First and last");
    await expect(note.locator("img, script")).toHaveCount(0);
    await page.getByLabel("Draft text").fill("A different draft");
    await expect(page.getByTitle("Rendered note preview")).toHaveCount(0);
    await page.getByRole("button", { name: "Close and clear draft" }).click();
    await expect(page.locator("iframe, textarea")).toHaveCount(0);
    expect(await page.evaluate(() => [localStorage.length, sessionStorage.length])).toEqual([0, 0]);
    expect(posts).toEqual([`${origin}/api/reading/open`, `${origin}/api/reading/preview`]);
    expect(outside).toEqual([]);
    expect(log).not.toContain("Fixture observation");
  } finally {
    server.kill();
    await finished;
  }
});
