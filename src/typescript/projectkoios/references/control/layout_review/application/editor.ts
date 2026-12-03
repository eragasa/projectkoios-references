import type {
  AttachmentValue,
  BlockUpdateValue,
  BoundingBox,
  DecisionAction,
  DecisionRequest,
  ReviewBlock,
  ReviewPage,
  ReviewView,
} from "../contracts";

export interface EditableBlock {
  readonly box: BoundingBox;
  readonly markdown: string;
  readonly type: string;
}

export interface AttachmentRelation {
  readonly parent: string;
  readonly role: string;
}

export interface EditorState {
  readonly activeId: string | null;
  readonly attachments: ReadonlyMap<string, AttachmentRelation>;
  readonly blocks: ReadonlyMap<string, EditableBlock>;
  readonly filter: string;
  readonly order: readonly string[];
  readonly parentId: string | null;
  readonly removed: ReadonlySet<string>;
  readonly selectedChildren: ReadonlySet<string>;
}

export type EditorAction =
  | { readonly type: "activate"; readonly blockId: string | null }
  | { readonly type: "set-filter"; readonly value: string }
  | { readonly type: "set-box"; readonly blockId: string; readonly box: BoundingBox }
  | { readonly type: "set-type"; readonly blockId: string; readonly blockType: string }
  | { readonly type: "set-markdown"; readonly blockId: string; readonly markdown: string }
  | { readonly type: "toggle-child"; readonly blockId: string }
  | { readonly type: "set-parent"; readonly blockId: string | null }
  | { readonly type: "attach-selected"; readonly role: string }
  | { readonly type: "detach"; readonly blockId: string }
  | { readonly type: "remove"; readonly blockId: string }
  | { readonly type: "restore"; readonly blockId: string }
  | { readonly type: "move"; readonly blockId: string; readonly delta: number }
  | { readonly type: "set-position"; readonly blockId: string; readonly position: number };

export function createEditorState(page: ReviewPage): EditorState {
  return {
    activeId: null,
    attachments: new Map(),
    blocks: new Map(
      page.blocks.map((block) => [
        block.block_id,
        {
          box: block.bounding_box_pixels,
          markdown: block.text,
          type: block.block_type,
        },
      ]),
    ),
    filter: "",
    order: page.blocks.map((block) => block.block_id),
    parentId: null,
    removed: new Set(),
    selectedChildren: new Set(),
  };
}

function updateBlock(
  state: EditorState,
  blockId: string,
  update: (block: EditableBlock) => EditableBlock,
): EditorState {
  const current = state.blocks.get(blockId);
  if (!current) return state;
  const blocks = new Map(state.blocks);
  blocks.set(blockId, update(current));
  return { ...state, blocks };
}

export function childrenOf(
  state: EditorState,
  parentId: string,
): readonly string[] {
  return [...state.attachments]
    .filter(([, relation]) => relation.parent === parentId)
    .map(([childId]) => childId);
}

export function editorReducer(
  state: EditorState,
  action: EditorAction,
): EditorState {
  switch (action.type) {
    case "activate":
      return { ...state, activeId: action.blockId };
    case "set-filter":
      return { ...state, filter: action.value };
    case "set-box":
      return updateBlock(state, action.blockId, (block) => ({
        ...block,
        box: action.box,
      }));
    case "set-type":
      return updateBlock(state, action.blockId, (block) => ({
        ...block,
        type: action.blockType,
      }));
    case "set-markdown":
      return updateBlock(state, action.blockId, (block) => ({
        ...block,
        markdown: action.markdown,
      }));
    case "toggle-child": {
      const selectedChildren = new Set(state.selectedChildren);
      if (selectedChildren.has(action.blockId)) {
        selectedChildren.delete(action.blockId);
      } else if (action.blockId !== state.parentId) {
        selectedChildren.add(action.blockId);
      }
      return { ...state, selectedChildren };
    }
    case "set-parent": {
      if (state.attachments.has(action.blockId ?? "")) return state;
      const selectedChildren = new Set(state.selectedChildren);
      if (action.blockId) selectedChildren.delete(action.blockId);
      return { ...state, parentId: action.blockId, selectedChildren };
    }
    case "attach-selected": {
      if (!state.parentId) return state;
      const attachments = new Map(state.attachments);
      const selected = [...state.selectedChildren].filter(
        (blockId) =>
          blockId !== state.parentId && !state.removed.has(blockId),
      );
      if (selected.length === 0) return state;
      for (const childId of selected) {
        attachments.set(childId, {
          parent: state.parentId,
          role: action.role,
        });
      }
      return {
        ...state,
        attachments,
        order: state.order.filter((blockId) => !selected.includes(blockId)),
        selectedChildren: new Set(),
      };
    }
    case "detach": {
      const relation = state.attachments.get(action.blockId);
      if (!relation) return state;
      const attachments = new Map(state.attachments);
      attachments.delete(action.blockId);
      const order = [...state.order];
      const parentIndex = order.indexOf(relation.parent);
      order.splice(parentIndex < 0 ? order.length : parentIndex + 1, 0, action.blockId);
      return { ...state, attachments, order };
    }
    case "remove": {
      if (childrenOf(state, action.blockId).length > 0) return state;
      const removed = new Set(state.removed);
      const attachments = new Map(state.attachments);
      const selectedChildren = new Set(state.selectedChildren);
      removed.add(action.blockId);
      attachments.delete(action.blockId);
      selectedChildren.delete(action.blockId);
      return {
        ...state,
        activeId: state.activeId === action.blockId ? null : state.activeId,
        attachments,
        order: state.order.filter((blockId) => blockId !== action.blockId),
        parentId: state.parentId === action.blockId ? null : state.parentId,
        removed,
        selectedChildren,
      };
    }
    case "restore": {
      const removed = new Set(state.removed);
      if (!removed.delete(action.blockId)) return state;
      return { ...state, order: [...state.order, action.blockId], removed };
    }
    case "move": {
      const index = state.order.indexOf(action.blockId);
      const target = index + action.delta;
      if (index < 0 || target < 0 || target >= state.order.length) return state;
      const order = [...state.order];
      [order[index], order[target]] = [order[target], order[index]];
      return { ...state, order };
    }
    case "set-position": {
      const index = state.order.indexOf(action.blockId);
      if (index < 0) return state;
      const target = Math.max(
        0,
        Math.min(state.order.length - 1, action.position - 1),
      );
      const order = [...state.order];
      order.splice(index, 1);
      order.splice(target, 0, action.blockId);
      return { ...state, order };
    }
  }
}

function originalById(page: ReviewPage): ReadonlyMap<string, ReviewBlock> {
  return new Map(page.blocks.map((block) => [block.block_id, block]));
}

export function blockUpdates(
  page: ReviewPage,
  state: EditorState,
): readonly BlockUpdateValue[] {
  const original = originalById(page);
  const updates: BlockUpdateValue[] = [];
  for (const [blockId, value] of state.blocks) {
    if (state.removed.has(blockId)) continue;
    const source = original.get(blockId);
    if (!source) continue;
    if (
      value.type !== source.block_type ||
      value.markdown !== source.text ||
      value.box.some(
        (coordinate, index) =>
          coordinate !== source.bounding_box_pixels[index],
      )
    ) {
      updates.push({
        block_id: blockId,
        block_type: value.type,
        bounding_box_pixels: value.box,
        replacement_markdown:
          value.markdown === source.text ? null : value.markdown,
      });
    }
  }
  return updates;
}

export function attachmentValues(
  state: EditorState,
): readonly AttachmentValue[] {
  const groups = new Map<string, AttachmentValue>();
  for (const [childId, relation] of state.attachments) {
    const key = JSON.stringify([relation.parent, relation.role]);
    const existing = groups.get(key);
    groups.set(key, {
      child_block_ids: [...(existing?.child_block_ids ?? []), childId],
      parent_block_id: relation.parent,
      role: relation.role,
    });
  }
  return [...groups.values()];
}

export function hasChanges(page: ReviewPage, state: EditorState): boolean {
  const machineOrder = page.blocks.map((block) => block.block_id);
  return (
    state.removed.size > 0 ||
    state.attachments.size > 0 ||
    blockUpdates(page, state).length > 0 ||
    state.order.length !== machineOrder.length ||
    state.order.some((blockId, index) => blockId !== machineOrder[index])
  );
}

export function decisionRequest(
  view: ReviewView,
  page: ReviewPage,
  state: EditorState,
  action: DecisionAction,
  reviewerId: string,
  notes: string,
): DecisionRequest {
  return {
    action,
    attachments: action === "correct" ? attachmentValues(state) : [],
    block_updates: action === "correct" ? blockUpdates(page, state) : [],
    expected_packet_sha256: view.packet_sha256,
    expected_previous_decision_sha256: view.decision_head.sha256,
    expected_previous_sequence: view.decision_head.sequence,
    notes,
    ordered_block_ids:
      action === "reject"
        ? []
        : action === "confirm"
          ? page.blocks.map((block) => block.block_id)
          : state.order,
    page_id: page.page_id,
    removed_block_ids: action === "correct" ? [...state.removed] : [],
    reviewer_id: reviewerId,
  };
}
