import {
  defineTool,
  type ToolDefinition,
} from "@earendil-works/pi-coding-agent";
import { Type } from "typebox";

const exactBinding = "^reference-document-binding:sha256:[0-9a-f]{64}$";
const safeIdentifier = "^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$";

export interface PiBindingSummary {
  readonly bindingId: string;
  readonly citekey: string;
  readonly title: string | null;
}

export interface ReferenceConsolePiToolPorts {
  readonly listBindings: () => Promise<readonly PiBindingSummary[]>;
  readonly receiveApprovedIntake: (
    intakeRequestId: string,
  ) => Promise<{ readonly receiptId: string }>;
  readonly startProcessing: (
    bindingId: string,
  ) => Promise<{ readonly state: "accepted" | "already_complete" }>;
}

function text(value: unknown) {
  return {
    content: [{ type: "text" as const, text: JSON.stringify(value) }],
    details: {},
  };
}

export function createReferenceConsolePiTools(
  ports: ReferenceConsolePiToolPorts,
): ToolDefinition[] {
  return [
    defineTool({
      name: "list_reference_bindings",
      label: "List reference bindings",
      description: "List reduced metadata for exact bindings in the configured References collection.",
      parameters: Type.Object({}, { additionalProperties: false }),
      execute: async () => text(await ports.listBindings()),
    }),
    defineTool({
      name: "receive_approved_reference_intake",
      label: "Receive approved reference intake",
      description: "Run one separately approved intake request by opaque ID. Never accepts a path, URL, credentials, or source bytes.",
      parameters: Type.Object({
        intake_request_id: Type.String({
          minLength: 1,
          maxLength: 128,
          pattern: safeIdentifier,
        }),
      }, { additionalProperties: false }),
      execute: async (_toolCallId, parameters) => text(
        await ports.receiveApprovedIntake(parameters.intake_request_id),
      ),
    }),
    defineTool({
      name: "start_reference_processing",
      label: "Start reference processing",
      description: "Start or reuse deterministic processing for one exact configured collection binding.",
      parameters: Type.Object({
        binding_id: Type.String({ pattern: exactBinding }),
      }, { additionalProperties: false }),
      execute: async (_toolCallId, parameters) => text({
        binding_id: parameters.binding_id,
        ...await ports.startProcessing(parameters.binding_id),
      }),
    }),
  ];
}
