import { describe, expect, test, vi } from "vitest";

import { createReferenceConsolePiTools } from "../server/reference-console-pi-tools.js";

const bindingId = `reference-document-binding:sha256:${"d".repeat(64)}`;

function toolByName(name: string) {
  const ports = {
    listBindings: vi.fn(() => Promise.resolve([{ bindingId, citekey: "Example2026", title: "Example" }])),
    receiveApprovedIntake: vi.fn(() => Promise.resolve({ receiptId: "receipt:approved-1" })),
    startProcessing: vi.fn(() => Promise.resolve({ state: "accepted" as const })),
  };
  const tool = createReferenceConsolePiTools(ports).find((value) => value.name === name);
  if (!tool) throw new Error(`Missing tool ${name}`);
  return { tool, ports };
}

describe("References console Pi tools", () => {
  test("exposes only bounded owner operations", () => {
    const tools = createReferenceConsolePiTools({
      listBindings: () => Promise.resolve([]),
      receiveApprovedIntake: () => Promise.resolve({ receiptId: "receipt:fixture" }),
      startProcessing: () => Promise.resolve({ state: "already_complete" }),
    });

    expect(tools.map((tool) => tool.name)).toEqual([
      "list_reference_bindings",
      "receive_approved_reference_intake",
      "start_reference_processing",
    ]);
    expect(JSON.stringify(tools.map((tool) => tool.parameters))).not.toMatch(/path|url|credential|bytes/i);
  });

  test("starts processing only through an exact binding port", async () => {
    const { tool, ports } = toolByName("start_reference_processing");

    const result = await tool.execute(
      "tool-call-1",
      { binding_id: bindingId },
      undefined,
      undefined,
      {} as never,
    );

    expect(ports.startProcessing).toHaveBeenCalledWith(bindingId);
    expect(result.content).toEqual([{ type: "text", text: JSON.stringify({ binding_id: bindingId, state: "accepted" }) }]);
  });

  test("intake accepts only an opaque approved request identity", async () => {
    const { tool, ports } = toolByName("receive_approved_reference_intake");

    await tool.execute(
      "tool-call-2",
      { intake_request_id: "approved-intake:17" },
      undefined,
      undefined,
      {} as never,
    );

    expect(ports.receiveApprovedIntake).toHaveBeenCalledWith("approved-intake:17");
  });
});
