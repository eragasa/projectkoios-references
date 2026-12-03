import { useEffect, useRef } from "react";
import {
  childrenOf,
  type EditorAction,
  type EditorState,
} from "../application/editor";
import type { BoundingBox, ReviewBlock, ReviewPage } from "../contracts";
import { MarkdownPreview } from "./MarkdownPreview";

interface TranscriptPanelProps {
  readonly blockTypes: readonly string[];
  readonly dispatch: (action: EditorAction) => void;
  readonly editor: EditorState;
  readonly onMessage: (message: string) => void;
  readonly page: ReviewPage;
}

interface BlockCardProps extends TranscriptPanelProps {
  readonly block: ReviewBlock;
  readonly child: boolean;
  readonly index: number;
}

function blockMatches(
  block: ReviewBlock,
  editor: EditorState,
): boolean {
  const filter = editor.filter.trim().toLocaleLowerCase();
  if (!filter) return true;
  const type = editor.blocks.get(block.block_id)?.type ?? block.block_type;
  return (
    block.block_id.toLocaleLowerCase().includes(filter) ||
    block.text.toLocaleLowerCase().includes(filter) ||
    (editor.blocks.get(block.block_id)?.markdown ?? "")
      .toLocaleLowerCase()
      .includes(filter) ||
    type.toLocaleLowerCase().includes(filter)
  );
}

function BoxInputs({
  blockId,
  dispatch,
  editor,
  onMessage,
  page,
}: Pick<
  BlockCardProps,
  "dispatch" | "editor" | "onMessage" | "page"
> & { readonly blockId: string }) {
  const box = editor.blocks.get(blockId)?.box;
  if (!box) return null;
  const names = ["x1", "y1", "x2", "y2"] as const;
  const update = (index: number, value: number) => {
    const next = [...box] as [number, number, number, number];
    next[index] = value;
    if (
      Number.isFinite(value) &&
      next[0] >= 0 &&
      next[1] >= 0 &&
      next[2] > next[0] &&
      next[3] > next[1] &&
      next[2] <= page.image.width &&
      next[3] <= page.image.height
    ) {
      dispatch({ type: "set-box", blockId, box: next });
    } else {
      onMessage("Box coordinates must remain inside the page.");
    }
  };
  return (
    <span className="box-inputs">
      {names.map((name, index) => (
        <label key={name}>
          {name}
          <input
            min={0}
            onChange={(event) => update(index, Number(event.target.value))}
            step={0.1}
            type="number"
            value={Math.round(box[index] * 1000) / 1000}
          />
        </label>
      ))}
    </span>
  );
}

function BlockCard(props: BlockCardProps) {
  const { block, child, dispatch, editor, index, onMessage } = props;
  const editable = editor.blocks.get(block.block_id);
  if (!editable) return null;
  const childIds = child ? [] : childrenOf(editor, block.block_id);
  const remove = () => {
    if (childIds.length > 0) {
      onMessage("Detach child boxes before removing their parent.");
      return;
    }
    dispatch({ type: "remove", blockId: block.block_id });
  };
  return (
    <article
      className={`block-card${child ? " child" : ""}${editor.activeId === block.block_id ? " active" : ""}`}
      data-block-id={block.block_id}
      onClick={(event) => {
        if (
          event.target instanceof Element &&
          event.target.closest("button,input,select,label,textarea,a")
        ) {
          return;
        }
        dispatch({ type: "activate", blockId: block.block_id });
      }}
    >
      <div className="block-heading">
        {child ? "Child fragment" : `Block ${index + 1}`} | {editable.type}
      </div>
      <div className="opaque-id">{block.block_id}</div>
      <details className="source-transcript">
        <summary>Immutable machine transcript</summary>
        <pre>{block.text || "[No extracted transcript text]"}</pre>
      </details>
      {editor.activeId === block.block_id ? (
        <div className="markdown-workspace">
          <label>
            Corrected Markdown
            <textarea
              aria-label={`Corrected Markdown for ${block.block_id}`}
              onChange={(event) => {
                const value = event.target.value;
                if (new TextEncoder().encode(value).length > 16_384) {
                  onMessage("Corrected Markdown must not exceed 16,384 UTF-8 bytes.");
                  return;
                }
                dispatch({
                  type: "set-markdown",
                  blockId: block.block_id,
                  markdown: value,
                });
              }}
              spellCheck
              value={editable.markdown}
            />
          </label>
          <section>
            <strong>Rendered preview</strong>
            <MarkdownPreview markdown={editable.markdown} />
          </section>
        </div>
      ) : (
        <MarkdownPreview markdown={editable.markdown} />
      )}
      <div className="controls">
        <button
          onClick={() =>
            dispatch({ type: "activate", blockId: block.block_id })
          }
          type="button"
        >
          Edit Markdown
        </button>
        <label>
          <input
            checked={editor.selectedChildren.has(block.block_id)}
            onChange={() =>
              dispatch({ type: "toggle-child", blockId: block.block_id })
            }
            type="checkbox"
          />
          Select as child
        </label>
        <label>
          Type
          <select
            onChange={(event) =>
              dispatch({
                type: "set-type",
                blockId: block.block_id,
                blockType: event.target.value,
              })
            }
            value={editable.type}
          >
            {props.blockTypes.map((blockType) => (
              <option key={blockType}>{blockType}</option>
            ))}
          </select>
        </label>
        <BoxInputs {...props} blockId={block.block_id} />
        {child ? (
          <>
            <button
              onClick={() =>
                dispatch({ type: "detach", blockId: block.block_id })
              }
              type="button"
            >
              Detach
            </button>
            <button onClick={remove} type="button">
              Remove
            </button>
          </>
        ) : (
          <>
            <label>
              Position
              <input
                max={editor.order.length}
                min={1}
                onChange={(event) =>
                  dispatch({
                    type: "set-position",
                    blockId: block.block_id,
                    position: Number(event.target.value),
                  })
                }
                type="number"
                value={index + 1}
              />
            </label>
            <button
              disabled={index === 0}
              onClick={() =>
                dispatch({ type: "move", blockId: block.block_id, delta: -1 })
              }
              type="button"
            >
              Up
            </button>
            <button
              disabled={index === editor.order.length - 1}
              onClick={() =>
                dispatch({ type: "move", blockId: block.block_id, delta: 1 })
              }
              type="button"
            >
              Down
            </button>
            <button
              onClick={() =>
                dispatch({ type: "set-parent", blockId: block.block_id })
              }
              type="button"
            >
              Set as parent
            </button>
            <button onClick={remove} type="button">
              Remove
            </button>
          </>
        )}
      </div>
      {childIds.length > 0 && (
        <div className="child-list">
          <strong>Attached fragments</strong>
          {childIds.map((childId) => {
            const childBlock = props.page.blocks.find(
              (candidate) => candidate.block_id === childId,
            );
            return childBlock ? (
              <BlockCard
                {...props}
                block={childBlock}
                child
                index={0}
                key={childId}
              />
            ) : null;
          })}
        </div>
      )}
    </article>
  );
}

export function TranscriptPanel(props: TranscriptPanelProps) {
  const root = useRef<HTMLElement>(null);
  useEffect(() => {
    if (!props.editor.activeId || !root.current) return;
    const card = [...root.current.querySelectorAll<HTMLElement>(".block-card")].find(
      (element) => element.dataset.blockId === props.editor.activeId,
    );
    card?.scrollIntoView({ block: "center" });
  }, [props.editor.activeId]);

  const byId = new Map(
    props.page.blocks.map((block) => [block.block_id, block]),
  );
  return (
    <aside ref={root}>
      <label className="filter-control">
        Filter transcript
        <input
          onChange={(event) =>
            props.dispatch({ type: "set-filter", value: event.target.value })
          }
          placeholder="text, ID, or type"
          type="search"
          value={props.editor.filter}
        />
      </label>
      <h2>Block transcript and corrections</h2>
      <div>
        {props.editor.order.map((blockId, index) => {
          const block = byId.get(blockId);
          if (!block) return null;
          const visible =
            blockMatches(block, props.editor) ||
            childrenOf(props.editor, blockId).some((childId) => {
              const child = byId.get(childId);
              return child ? blockMatches(child, props.editor) : false;
            });
          return visible ? (
            <BlockCard
              {...props}
              block={block}
              child={false}
              index={index}
              key={blockId}
            />
          ) : null;
        })}
      </div>
      {props.editor.removed.size > 0 && (
        <section>
          <h2>Removed boxes</h2>
          {[...props.editor.removed].map((blockId) => (
            <div className="removed-card" key={blockId}>
              <span className="opaque-id">{blockId}</span>
              <button
                onClick={() => props.dispatch({ type: "restore", blockId })}
                type="button"
              >
                Restore
              </button>
            </div>
          ))}
        </section>
      )}
    </aside>
  );
}
