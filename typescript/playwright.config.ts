import { tmpdir } from "node:os";
import path from "node:path";
import { defineConfig } from "@playwright/test";

const configuredChrome = process.env.PROJECTKOIOS_CHROME_EXECUTABLE?.trim();

export default defineConfig({
  testDir: "./tests/e2e",
  outputDir: path.join(
    tmpdir(),
    "projectkoios-references-workspace-e2e",
  ),
  fullyParallel: false,
  workers: 1,
  timeout: 45_000,
  expect: { timeout: 10_000 },
  reporter: [["line"]],
  use: {
    headless: true,
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
    video: "off",
    ...(configuredChrome
      ? { launchOptions: { executablePath: configuredChrome } }
      : { channel: "chrome" }),
  },
});
