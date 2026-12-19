import { render, screen } from "@testing-library/react";
import { expect, test } from "vitest";

import { App } from "../../src/web/App.js";

test("presents saved processing as the References console", () => {
  render(<App />);
  expect(screen.getByRole("heading", { name: "References console" })).toBeVisible();
  expect(screen.getByRole("heading", { name: "Ingestion activity" })).toBeVisible();
});
