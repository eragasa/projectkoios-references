import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, test, vi } from "vitest";

import type {
  PiInteractionClient,
  PiInteractionRequest,
} from "@projectkoios/references-workspace/console/pi-interaction";

import { PiInteractionPanel } from "../../src/web/PiInteractionPanel.js";

const bindingId = `reference-document-binding:sha256:${"b".repeat(64)}`;

function deferred() {
  let resolve!: () => void;
  const promise = new Promise<void>((done) => {
    resolve = done;
  });
  return { promise, resolve };
}

test("attaches the exact selected revision and lets accepted processing outlive the panel", async () => {
  const processing = deferred();
  const processingStarted = vi.fn();
  const submit = vi.fn((request: PiInteractionRequest) => {
    processingStarted(request.selectedPassage.bindingId);
    void processing.promise;
    return Promise.resolve({ requestId: "pi-request:component-1", state: "accepted" as const });
  });
  const client: PiInteractionClient = {
    loadConfiguration: vi.fn(() => Promise.resolve({
      available: true,
      modelLabel: "approved-local/model",
      privateSourceTextAllowed: true,
    })),
    submit,
    loadStatus: vi.fn(() => Promise.resolve({
      requestId: "pi-request:component-1",
      state: "running" as const,
      response: null,
    })),
  };
  const loadBindings = vi.fn(() => Promise.resolve([{ bindingId, label: "Example2026 — Exact source" }]));
  const user = userEvent.setup();
  const view = render(<PiInteractionPanel client={client} loadBindings={loadBindings} />);

  await user.selectOptions(await screen.findByRole("combobox", { name: "Reference" }), bindingId);
  await user.type(screen.getByRole("textbox", { name: "Selected source revision" }), "semantic-transcript:revision:9");
  await user.type(screen.getByRole("textbox", { name: "Selected passage" }), "Private exact passage, line 1.\nLine 2.");

  const preview = screen.getByRole("complementary", { name: "Passage attachment preview" });
  expect(preview).toHaveTextContent("semantic-transcript:revision:9");
  expect(preview).toHaveTextContent("Private exact passage, line 1. Line 2.");

  await user.type(screen.getByRole("textbox", { name: "Question or permitted action" }), "Start the permitted ingestion job.");
  const send = screen.getByRole("button", { name: "Send to Pi" });
  expect(send).toBeDisabled();
  await user.click(screen.getByRole("checkbox", { name: /permit the configured model/i }));
  await user.click(send);

  expect(await screen.findByRole("status")).toHaveTextContent("pi-request:component-1");
  expect(submit).toHaveBeenCalledWith({
    question: "Start the permitted ingestion job.",
    selectedPassage: {
      bindingId,
      sourceRevision: "semantic-transcript:revision:9",
      passage: "Private exact passage, line 1.\nLine 2.",
    },
    sharePrivateSourceText: true,
  });
  expect(processingStarted).toHaveBeenCalledWith(bindingId);

  view.unmount();
  processing.resolve();
  await expect(processing.promise).resolves.toBeUndefined();
});

test("requires fresh permission after the attached passage changes", async () => {
  const client: PiInteractionClient = {
    loadConfiguration: vi.fn(() => Promise.resolve({
      available: true,
      modelLabel: "approved-local/model",
      privateSourceTextAllowed: true,
    })),
    submit: vi.fn(),
    loadStatus: vi.fn(),
  };
  const user = userEvent.setup();
  render(<PiInteractionPanel
    client={client}
    loadBindings={() => Promise.resolve([{ bindingId, label: "Example" }])}
  />);

  await user.selectOptions(await screen.findByRole("combobox", { name: "Reference" }), bindingId);
  await user.type(screen.getByRole("textbox", { name: "Selected source revision" }), "revision-1");
  const passage = screen.getByRole("textbox", { name: "Selected passage" });
  await user.type(passage, "Exact passage.");
  await user.type(screen.getByRole("textbox", { name: "Question or permitted action" }), "Explain it.");
  const permission = screen.getByRole("checkbox", { name: /permit the configured model/i });
  const send = screen.getByRole("button", { name: "Send to Pi" });
  await user.click(permission);
  expect(send).toBeEnabled();

  await user.type(passage, " Changed.");

  expect(permission).not.toBeChecked();
  expect(send).toBeDisabled();
});

test("copies the exact saved-page selection into a draft without reusing permission", async () => {
  const submit = vi.fn();
  const client: PiInteractionClient = {
    loadConfiguration: () => Promise.resolve({
      available: true,
      modelLabel: "approved-local/model",
      privateSourceTextAllowed: true,
    }),
    submit,
    loadStatus: vi.fn(),
  };
  const loadBindings = () => Promise.resolve([{ bindingId, label: "Example" }]);
  const user = userEvent.setup();
  const view = render(<PiInteractionPanel client={client} loadBindings={loadBindings} />);
  const permission = await screen.findByRole("checkbox", { name: /permit the configured model/i });
  await user.click(permission);
  await user.type(screen.getByRole("textbox", { name: "Question or permitted action" }), "Explain it.");

  view.rerender(<PiInteractionPanel client={client} loadBindings={loadBindings} attachedPassage={{
    bindingId,
    sourceRevision: "manifest:reader-fixture",
    passage: " Exact selected text. ",
  }} />);

  expect(screen.getByRole("combobox", { name: "Reference" })).toHaveValue(bindingId);
  expect(screen.getByRole("textbox", { name: "Selected source revision" })).toHaveValue("manifest:reader-fixture");
  expect(screen.getByRole("textbox", { name: "Selected passage" })).toHaveValue(" Exact selected text. ");
  expect(permission).not.toBeChecked();
  expect(screen.getByRole("button", { name: "Send to Pi" })).toBeDisabled();
  expect(submit).not.toHaveBeenCalled();
});

test("blocks passage submission when the configured model lacks permission", async () => {
  const submit = vi.fn();
  const client: PiInteractionClient = {
    loadConfiguration: vi.fn(() => Promise.resolve({
      available: true,
      modelLabel: "remote/model",
      privateSourceTextAllowed: false,
    })),
    submit,
    loadStatus: vi.fn(),
  };
  render(<PiInteractionPanel client={client} loadBindings={() => Promise.resolve([{ bindingId, label: "Example" }])} />);

  expect(await screen.findByRole("alert")).toHaveTextContent("not approved to receive private source text");
  await waitFor(() => expect(screen.getByRole("button", { name: "Send to Pi" })).toBeDisabled());
  expect(submit).not.toHaveBeenCalled();
});

test("displays the bounded assistant response after completion", async () => {
  const client: PiInteractionClient = {
    loadConfiguration: vi.fn(() => Promise.resolve({
      available: true,
      modelLabel: "approved-local/model",
      privateSourceTextAllowed: true,
    })),
    submit: vi.fn(() => Promise.resolve({
      requestId: "pi-request:component-response",
      state: "accepted" as const,
    })),
    loadStatus: vi.fn(() => Promise.resolve({
      requestId: "pi-request:component-response",
      state: "complete" as const,
      response: "Synthetic bounded assistant response.",
    })),
  };
  const user = userEvent.setup();
  render(<PiInteractionPanel
    client={client}
    loadBindings={() => Promise.resolve([{ bindingId, label: "Example" }])}
  />);

  await user.selectOptions(await screen.findByRole("combobox", { name: "Reference" }), bindingId);
  await user.type(screen.getByRole("textbox", { name: "Selected source revision" }), "revision-1");
  await user.type(screen.getByRole("textbox", { name: "Selected passage" }), "Synthetic passage.");
  await user.type(screen.getByRole("textbox", { name: "Question or permitted action" }), "Explain it.");
  await user.click(screen.getByRole("checkbox", { name: /permit the configured model/i }));
  await user.click(screen.getByRole("button", { name: "Send to Pi" }));

  expect(await screen.findByRole("article", { name: "Pi response" })).toHaveTextContent(
    "Synthetic bounded assistant response.",
  );
});
