import {
  SessionManager,
  createAgentSession,
} from "@earendil-works/pi-coding-agent";
import { describe, expect, test } from "vitest";

describe("Pi harness SDK compatibility", () => {
  test("loads the pinned SDK without creating a provider session", () => {
    expect(createAgentSession).toBeTypeOf("function");
  });

  test("supports isolated in-memory session evidence", () => {
    const manager = SessionManager.inMemory(process.cwd());

    expect(manager.isPersisted()).toBe(false);
    expect(manager.getCwd()).toBe(process.cwd());
    expect(manager.getEntries()).toEqual([]);

    manager.appendSessionInfo("References console fixture");
    expect(manager.getSessionName()).toBe("References console fixture");
    expect(manager.getSessionFile()).toBeUndefined();
  });
});
