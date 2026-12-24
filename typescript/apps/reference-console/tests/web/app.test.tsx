import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, test } from "vitest";

import { App } from "../../src/web/App.js";

test("presents saved processing and the consolidated package roots", async () => {
  const user = userEvent.setup();
  render(<App />);

  expect(
    screen.getByRole("heading", { name: "References console" }),
  ).toBeVisible();
  expect(
    screen.getByRole("heading", { name: "Extraction warning review" }),
  ).toBeVisible();
  expect(
    screen.getByRole("heading", { name: "Ingestion activity" }),
  ).toBeVisible();
  expect(
    screen.getByRole("heading", { name: "Ask Pi about a passage" }),
  ).toBeVisible();
  const summary = screen.getByText("Workspace package roots", {
    selector: "summary",
  });
  expect(summary.closest("details")).not.toHaveAttribute("open");

  await user.click(summary);

  expect(summary.closest("details")).toHaveAttribute("open");
  expect(
    screen.getByRole("list", { name: "Active package roots" }),
  ).toHaveTextContent("projectkoios-rendering");
  expect(screen.getAllByRole("listitem")).toHaveLength(5);
});
