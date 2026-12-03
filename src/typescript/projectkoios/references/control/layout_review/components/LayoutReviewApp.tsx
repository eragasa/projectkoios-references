import { Annotorious } from "@annotorious/react";
import { useCallback, useEffect, useReducer, useState } from "react";
import { appendDecision, loadReview } from "../api";
import {
  attachmentValues,
  blockUpdates,
  childrenOf,
  createEditorState,
  decisionRequest,
  editorReducer,
  hasChanges,
} from "../application/editor";
import type {
  BoundingBox,
  DecisionAction,
  ReviewPage,
  ReviewView,
} from "../contracts";
import { PageAnnotationCanvas } from "./PageAnnotationCanvas";
import { TranscriptPanel } from "./TranscriptPanel";

interface PageEditorProps {
  readonly onDecision: (sequence: number, sha256: string) => void;
  readonly page: ReviewPage;
  readonly view: ReviewView;
}

function MachineEvidence({ page, view }: { page: ReviewPage; view: ReviewView }) {
  return (
    <details>
      <summary>Machine evidence</summary>
      <p>Packet SHA-256: {view.packet_sha256}</p>
      <p>Result ID: {page.result_id}</p>
      {page.ambiguity_evidence.map((value) => (
        <p className="ambiguity" key={value}>
          Ambiguity: {value}
        </p>
      ))}
      {page.warnings.map((value) => (
        <p className="warning" key={value}>
          Warning: {value}
        </p>
      ))}
      {page.blocks.flatMap((block) => [
        ...block.ambiguity_evidence.map((value) => (
          <p className="ambiguity" key={`${block.block_id}-${value}`}>
            Block {block.block_id}: {value}
          </p>
        )),
        ...block.overlaps.map((overlap) => (
          <p
            className="overlap"
            key={`${block.block_id}-${overlap.block_id}`}
          >
            Overlap {block.block_id} / {overlap.block_id} ({overlap.intersection_ratio}): {overlap.evidence}
          </p>
        )),
      ])}
    </details>
  );
}

function PageEditor({ onDecision, page, view }: PageEditorProps) {
  const [editor, dispatch] = useReducer(
    editorReducer,
    page,
    createEditorState,
  );
  const [reviewerId, setReviewerId] = useState("");
  const [notes, setNotes] = useState("");
  const [role, setRole] = useState(view.attachment_roles[0] ?? "other_child");
  const [message, setMessage] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const changed = hasChanges(page, editor);
  const updates = blockUpdates(page, editor);
  const relations = attachmentValues(editor);

  useEffect(() => {
    setMessage(
      `Top-level blocks: ${editor.order.length} | attached fragments: ${editor.attachments.size} | removed: ${editor.removed.size} | changed blocks: ${updates.length} | selected children: ${editor.selectedChildren.size}`,
    );
  }, [editor, updates.length]);

  const activate = useCallback(
    (blockId: string | null) => dispatch({ type: "activate", blockId }),
    [],
  );
  const setBox = useCallback(
    (blockId: string, box: BoundingBox) =>
      dispatch({ type: "set-box", blockId, box }),
    [],
  );
  const remove = useCallback(
    (blockId: string) => {
      if (childrenOf(editor, blockId).length > 0) {
        setMessage("Detach child boxes before removing their parent.");
        return;
      }
      dispatch({ type: "remove", blockId });
    },
    [editor],
  );

  const attach = () => {
    if (!editor.parentId) {
      setMessage("Choose a parent block first.");
      return;
    }
    if (
      [...editor.selectedChildren].filter(
        (blockId) =>
          blockId !== editor.parentId && !editor.removed.has(blockId),
      ).length === 0
    ) {
      setMessage("Select at least one child fragment.");
      return;
    }
    dispatch({ type: "attach-selected", role });
  };

  const submit = async (action: DecisionAction) => {
    setSubmitting(true);
    try {
      const result = await appendDecision(
        decisionRequest(view, page, editor, action, reviewerId, notes),
      );
      onDecision(result.sequence, result.sha256);
      setMessage(`Appended sequence ${result.sequence} (${result.sha256})`);
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "invalid_decision");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <>
      <section className="toolbar">
        <label>
          Reviewer
          <input
            autoComplete="off"
            maxLength={512}
            onChange={(event) => setReviewerId(event.target.value)}
            value={reviewerId}
          />
        </label>
        <label>
          Notes
          <textarea
            maxLength={8192}
            onChange={(event) => setNotes(event.target.value)}
            value={notes}
          />
        </label>
        <div className="attach-bar">
          <strong>Attach selected fragments</strong>
          <span>Parent: {editor.parentId ?? "none"}</span>
          <label>
            Role
            <select onChange={(event) => setRole(event.target.value)} value={role}>
              {view.attachment_roles.map((value) => (
                <option key={value}>{value}</option>
              ))}
            </select>
          </label>
          <button onClick={attach} type="button">
            Attach to parent
          </button>
        </div>
        <div className="actions">
          <button
            disabled={changed || submitting}
            onClick={() => void submit("confirm")}
            type="button"
          >
            Confirm unchanged
          </button>
          <button
            disabled={!changed || submitting}
            onClick={() => void submit("correct")}
            type="button"
          >
            Append corrections
          </button>
          <button
            disabled={submitting}
            onClick={() => void submit("reject")}
            type="button"
          >
            Reject page result
          </button>
        </div>
        <p className="status">{message}</p>
      </section>
      <Annotorious>
        <section className="workspace">
          <PageAnnotationCanvas
            editor={editor}
            onActivate={activate}
            onBoxChange={setBox}
            onRemove={remove}
            page={page}
          />
          <div className="review-side">
            <TranscriptPanel
              blockTypes={view.block_types}
              dispatch={dispatch}
              editor={editor}
              onMessage={setMessage}
              page={page}
            />
            <MachineEvidence page={page} view={view} />
          </div>
        </section>
      </Annotorious>
      <p className="correction-summary">
        Pending attachments: {relations.length}; pending block updates: {updates.length}.
      </p>
    </>
  );
}

export function LayoutReviewApp() {
  const [view, setView] = useState<ReviewView | null>(null);
  const [pageId, setPageId] = useState<string | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    void loadReview()
      .then((loaded) => {
        setView(loaded);
        setPageId(loaded.pages[0]?.page_id ?? null);
      })
      .catch((failure: unknown) =>
        setError(
          failure instanceof Error
            ? failure.message
            : "Unable to load the private review packet.",
        ),
      );
  }, []);

  if (error) return <main><p>{error}</p></main>;
  if (!view || !pageId) return <main><p>Loading private review packet...</p></main>;
  const page = view.pages.find((candidate) => candidate.page_id === pageId);
  if (!page) return <main><p>Selected page is unavailable.</p></main>;

  const recordDecision = (sequence: number, sha256: string) => {
    setView({
      ...view,
      decision_head: { sequence, sha256 },
    });
  };

  return (
    <>
      <header>
        <h1>Provisional private layout correction</h1>
        <p>
          Source evidence stays immutable. Corrections are append-only local
          overrides and do not establish transcription, readiness, scientific
          validity, rights, or publication acceptance.
        </p>
      </header>
      <main>
        <label className="page-control">
          Page
          <select onChange={(event) => setPageId(event.target.value)} value={pageId}>
            {view.pages.map((candidate) => (
              <option key={candidate.page_id} value={candidate.page_id}>
                {candidate.page_index + 1} - {candidate.page_id}
              </option>
            ))}
          </select>
        </label>
        <PageEditor
          key={page.page_id}
          onDecision={recordDecision}
          page={page}
          view={view}
        />
      </main>
    </>
  );
}
