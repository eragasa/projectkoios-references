import { describe, expect, it } from "vitest";
import {
  attachmentValues,
  blockUpdates,
  createEditorState,
  editorReducer,
  hasChanges,
} from "../application/editor";
import type { ReviewPage } from "../contracts";

const page: ReviewPage = {
  ambiguity_evidence: [],
  blocks: [
    {
      ambiguity_evidence: [],
      block_id: "block:a",
      block_type: "paragraph",
      bounding_box_pixels: [0, 0, 50, 50],
      order_index: 0,
      overlaps: [],
      text: "Parent",
    },
    {
      ambiguity_evidence: [],
      block_id: "block:b",
      block_type: "text",
      bounding_box_pixels: [10, 10, 20, 20],
      order_index: 1,
      overlaps: [],
      text: "x",
    },
  ],
  image: {
    byte_size: 1,
    height: 100,
    media_type: "image/png",
    sha256: "0".repeat(64),
    width: 100,
  },
  image_url: "/image",
  page_id: "page:1",
  page_index: 0,
  result_id: "result:1",
  warnings: [],
};

describe("editor state", () => {
  it("attaches an inline equation without losing source IDs", () => {
    let state = createEditorState(page);
    state = editorReducer(state, { type: "set-parent", blockId: "block:a" });
    state = editorReducer(state, { type: "toggle-child", blockId: "block:b" });
    state = editorReducer(state, {
      type: "attach-selected",
      role: "inline_equation",
    });

    expect(state.order).toEqual(["block:a"]);
    expect(attachmentValues(state)).toEqual([
      {
        child_block_ids: ["block:b"],
        parent_block_id: "block:a",
        role: "inline_equation",
      },
    ]);
    expect(hasChanges(page, state)).toBe(true);
  });

  it("records geometry and type replacements", () => {
    let state = createEditorState(page);
    state = editorReducer(state, {
      type: "set-box",
      blockId: "block:a",
      box: [1, 2, 51, 52],
    });
    state = editorReducer(state, {
      type: "set-type",
      blockId: "block:a",
      blockType: "heading",
    });

    expect(blockUpdates(page, state)).toEqual([
      {
        block_id: "block:a",
        block_type: "heading",
        bounding_box_pixels: [1, 2, 51, 52],
        replacement_markdown: null,
      },
    ]);
  });

  it("records Markdown separately from immutable source text", () => {
    let state = createEditorState(page);
    state = editorReducer(state, {
      type: "set-markdown",
      blockId: "block:a",
      markdown: "Corrected **text** with $x^2$.",
    });

    expect(blockUpdates(page, state)).toEqual([
      {
        block_id: "block:a",
        block_type: "paragraph",
        bounding_box_pixels: [0, 0, 50, 50],
        replacement_markdown: "Corrected **text** with $x^2$.",
      },
    ]);
  });

  it("will not remove a parent until its children are detached", () => {
    let state = createEditorState(page);
    state = editorReducer(state, { type: "set-parent", blockId: "block:a" });
    state = editorReducer(state, { type: "toggle-child", blockId: "block:b" });
    state = editorReducer(state, {
      type: "attach-selected",
      role: "inline_citation",
    });
    const unchanged = editorReducer(state, {
      type: "remove",
      blockId: "block:a",
    });
    expect(unchanged).toBe(state);
  });
});
