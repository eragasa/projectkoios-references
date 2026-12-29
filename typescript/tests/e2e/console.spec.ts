import { execFile, spawn } from "node:child_process";
import { mkdtemp, readdir, realpath, rm } from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";
import { promisify } from "node:util";
import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";

const repository = path.resolve(import.meta.dirname, "../../..");
const python = path.join(repository, ".venv/bin/python");
const app = path.join(repository, "python/apps/reference-console/console.py");
const fixture = path.join(repository, "python/apps/reference-console/tests/browser_fixture.py");
const web = path.join(repository, "typescript/apps/reference-console/dist/web");
const bibliography = path.join(repository, "bibliography/references.bib");
const execute = promisify(execFile);

async function sqliteDump(database: string) {
  const script = [
    "import sqlite3, sys",
    "connection = sqlite3.connect(sys.argv[1])",
    "print('\\n'.join(connection.iterdump()))",
    "connection.close()",
  ].join("; ");
  const result = await execute(python, ["-c", script, database], {
    cwd: repository,
    timeout: 15_000,
  });
  return result.stdout;
}

function launch(args: string[]) {
  const child = spawn(python, args, { cwd: repository });
  let diagnostic = "";
  child.stderr.setEncoding("utf8").on("data", (chunk: string) => { diagnostic += chunk; });
  const finished = new Promise<number | null>((resolve) => {
    child.on("close", resolve);
    child.on("error", (error) => { diagnostic += String(error); });
  });
  return {
    child, finished, diagnostic: () => diagnostic,
    async stop() {
      if (child.exitCode === null && child.signalCode === null) child.kill("SIGKILL");
      await finished;
    },
  };
}

test("processes a bibliography and observes only the admitted collection", async ({ page }) => {
  const root = await mkdtemp(path.join(await realpath(tmpdir()), "koios-console-browser-"));
  const jobs = path.join(root, "jobs");
  const processes: ReturnType<typeof launch>[] = [];
  try {
    const seeded = await execute(python, [fixture, root], { cwd: repository, timeout: 15_000 });
    const { "browser-in": admitted, "browser-out": other, digest } = JSON.parse(seeded.stdout) as {
      "browser-in": string; "browser-out": string; digest: string;
    };
    const catalog = path.join(root, "catalog/catalog.sqlite3");
    const catalogBefore = await sqliteDump(catalog);
    const observer = launch([
      app, "--catalog", catalog,
      "--objects", path.join(root, "objects"), "--jobs", jobs,
      "--collection", "browser-in", "serve", "--port", "0", "--web-dist", web,
      "--page-view-binding", admitted,
    ]);
    processes.push(observer);
    const serving = /Uvicorn running on (http:\/\/127\.0\.0\.1:\d+)/;
    await expect.poll(observer.diagnostic).toMatch(serving);
    const origin = serving.exec(observer.diagnostic())?.[1];
    if (!origin) throw new Error("Observer did not report a loopback origin");
    const requests: Array<{ url: string; method: string }> = [];
    page.on("request", (request) => requests.push({ url: request.url(), method: request.method() }));

    const otherStatus = await page.request.get(`${origin}/api/reader/bindings/${encodeURIComponent(other)}/processing`);
    expect(otherStatus.status()).toBe(404);
    expect(await otherStatus.json()).toEqual({ detail: "unknown_binding" });
    const otherPage = await page.request.get(`${origin}/api/reader/bindings/${encodeURIComponent(other)}/pages/1`);
    expect(otherPage.status()).toBe(404);
    expect(await otherPage.json()).toEqual({ detail: "page_content_not_allowed" });
    const unexposedPdf = await page.request.get(`${origin}/api/reader/bindings/${encodeURIComponent(admitted)}/pdf`);
    expect(unexposedPdf.status()).toBe(404);

    await page.goto(origin, { waitUntil: "domcontentloaded" });
    await expect(page.getByRole("heading", { name: "References console" })).toBeVisible();
    await expect(page.getByRole("heading", { name: "Ask Pi about a passage" })).toBeVisible();
    await expect(page.getByText("Pi is not configured for this console.")).toBeVisible();

    await page
      .getByLabel("Asserted repository")
      .fill("projectkoios-references");
    await page.getByLabel("Asserted source revision").fill(
      "d1148ed5a7ecf65404f68dd8fd92a64519d5b983",
    );
    await page.getByLabel("Bibliography file").setInputFiles(bibliography);
    await expect(page.getByLabel("Bibliography content")).toHaveValue(
      /padbergHoffmann2015/,
    );
    await page.getByRole("button", { name: "Process bibliography" }).click();

    const result = page.getByRole("region", { name: "Processing result" });
    await expect(result).toContainText(
      "6e66256c993712a2423596dfc82976cf51af06f119838b6e3a486d20f0266f19",
    );
    await expect(result).toContainText("padbergHoffmann2015");
    await expect(result).toContainText("10.4236/jcc.2015.32002");
    await expect(result).toContainText("proposed-noncanonical");
    await expect(result).toContainText("No review diagnostics.");
    expect(await sqliteDump(catalog)).toBe(catalogBefore);

    await page.getByText("Workspace package roots", { exact: true }).click();
    const packageRoots = page.getByRole("list", { name: "Active package roots" });
    await expect(packageRoots.getByRole("listitem")).toHaveText([
      "projectkoios-references: projectkoios.references",
      "projectkoios-ingestion: projectkoios.ingestion",
      "projectkoios-search: projectkoios.search",
      "projectkoios-rendering: projectkoios.rendering",
      "projectkoios-integration-pybtex: projectkoios.integration.pybtex",
    ]);
    const select = page.getByRole("combobox", { name: "Reference" });
    await expect(select.getByRole("option")).toHaveText(["Choose a bound reference", "BrowserIn — Equation fixture"]);
    await select.selectOption(admitted);
    await expect(page.getByRole("status")).toContainText("No saved processing run");
    expect(await readdir(jobs)).toEqual([]);

    const worker = launch([fixture, root, "--worker-digest", digest]);
    processes.push(worker);
    await expect(page.getByRole("status")).toContainText("Verifying PDF");
    await page.reload({ waitUntil: "domcontentloaded" });
    await select.selectOption(admitted);
    await expect(page.getByRole("status")).toContainText("Verifying PDF");
    expect(worker.child.exitCode).toBeNull();
    worker.child.stdin.end("continue\n");
    expect(await worker.finished, worker.diagnostic()).toBe(0);
    await expect(page.getByRole("status")).toContainText("Deterministic processing complete");
    await expect(page.getByText("2 pages extracted", { exact: true })).toBeVisible();
    await expect(page.getByText("1 equation candidate", { exact: true })).toBeVisible();
    await page.getByLabel("Physical PDF page").fill("2");
    await page.getByRole("button", { name: "Open saved page" }).click();
    const saved = page.getByRole("article", { name: "Saved physical page" });
    await expect(saved.getByRole("heading", { name: "Physical page 2" })).toBeVisible();
    await expect(saved.getByLabel("Exact saved text")).toHaveValue("Saved native text <plain>.");
    await expect(saved.getByText("Automatic layout (unreviewed)")).toBeVisible();
    await expect(saved.getByText("Ambiguous", { exact: true })).toBeVisible();
    await expect(saved.getByText(/Nonzero page rotation/)).toBeVisible();
    await saved.getByLabel("Exact saved text").evaluate((element: HTMLTextAreaElement) => {
      element.focus();
      element.setSelectionRange(0, 12);
    });
    await saved.getByRole("button", { name: "Use selection in Pi draft" }).click();
    await expect(saved.getByText("Selection copied to the Pi draft. Nothing was sent.")).toBeVisible();
    expect(requests.filter(({ url }) => url.endsWith("/processing/events"))).toHaveLength(2);
    expect(
      requests.filter(({ url }) =>
        url.endsWith("/api/bibliographies/process"),
      ),
    ).toEqual([
      {
        url: `${origin}/api/bibliographies/process`,
        method: "POST",
      },
    ]);
    expect(
      requests.every(
        ({ url, method }) =>
          new URL(url).origin === origin &&
          (method === "GET" ||
            (method === "POST" &&
              url.endsWith("/api/bibliographies/process"))),
      ),
    ).toBe(true);
    expect(requests.some(({ url }) => url.endsWith("/processing"))).toBe(false);

    const health = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"]).analyze();
    expect(health.violations).toEqual([]);
  } finally {
    await Promise.all(processes.map((process) => process.stop()));
    await rm(root, { recursive: true, force: true });
  }
});
