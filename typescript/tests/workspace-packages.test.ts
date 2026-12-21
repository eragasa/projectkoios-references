import { access } from "node:fs/promises";
import { describe, expect, test } from "vitest";

import { WORKSPACE_PACKAGES } from "../src/projectkoios/references/console/workspace-packages.js";

describe("consolidated workspace package roots", () => {
  test("names all five active Python distributions in stable order", () => {
    expect(WORKSPACE_PACKAGES.map((value) => value.distribution)).toEqual([
      "projectkoios-references",
      "projectkoios-ingestion",
      "projectkoios-search",
      "projectkoios-rendering",
      "projectkoios-integration-pybtex",
    ]);
  });

  test.each(WORKSPACE_PACKAGES)(
    "$distribution source root exists",
    async ({ sourceRoot }) => {
      await expect(
        access(new URL(`../../${sourceRoot}/`, import.meta.url)),
      ).resolves.toBeUndefined();
    },
  );
});
