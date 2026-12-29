import { type FormEvent, useEffect, useRef, useState } from "react";

import { MAX_PASSAGE_LENGTH, type SelectedPassage } from "@projectkoios/references-workspace/console/passage-selection";
import {
  loadSavedPage,
  MAX_PHYSICAL_PAGE_NUMBER,
  SAVED_PAGE_ERROR,
  SavedPageLoadError,
  type SavedPage,
} from "@projectkoios/references-workspace/console/saved-page";

const layoutLabels = {
  empty: "Empty",
  one_column: "One column",
  multi_column: "Multiple columns",
  ambiguous: "Ambiguous",
};

function pageError(error: unknown): string {
  if (error instanceof SavedPageLoadError) {
    switch (error.code) {
      case SAVED_PAGE_ERROR.UNKNOWN_BINDING:
      case SAVED_PAGE_ERROR.NOT_ALLOWED:
        return "Saved page viewing is not enabled for this reference.";
      case SAVED_PAGE_ERROR.NOT_FOUND:
        return "No saved text for this physical page.";
      case SAVED_PAGE_ERROR.ARTIFACT_INVALID:
        return "The saved page could not be verified.";
    }
  }
  return "Saved page viewing is unavailable.";
}

// Textarea selection offsets count CRLF as a single line break. Convert them
// back to offsets into the verified source rather than copying DOM text.
function sourceOffset(text: string, offset: number): number {
  let result = offset;
  for (let cr = text.indexOf("\r\n"); cr !== -1 && cr < result; cr = text.indexOf("\r\n", cr + 2)) {
    result += 1;
  }
  return result;
}

interface SavedPageViewerProps {
  readonly bindingId: string;
  readonly onAttachPassage?: ((passage: SelectedPassage) => void) | undefined;
}

export function SavedPageViewer({ bindingId, onAttachPassage }: SavedPageViewerProps) {
  const [number, setNumber] = useState("1");
  const [page, setPage] = useState<SavedPage | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [attachmentNotice, setAttachmentNotice] = useState<string | null>(null);
  const request = useRef<AbortController | null>(null);
  const text = useRef<HTMLTextAreaElement | null>(null);

  useEffect(() => () => request.current?.abort(), []);

  async function view(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    request.current?.abort();
    const controller = new AbortController();
    request.current = controller;
    setPage(null);
    setError(null);
    setAttachmentNotice(null);
    setLoading(true);
    try {
      const saved = await loadSavedPage(bindingId, Number(number), controller.signal);
      if (!controller.signal.aborted) setPage(saved);
    } catch (failure) {
      if (!controller.signal.aborted) setError(pageError(failure));
    } finally {
      if (!controller.signal.aborted) setLoading(false);
    }
  }

  function attach() {
    if (!text.current || !page || !onAttachPassage) return;
    const { selectionStart, selectionEnd } = text.current;
    const passage = page.text.slice(
      sourceOffset(page.text, selectionStart),
      sourceOffset(page.text, selectionEnd),
    );
    if (!passage.trim() || passage.length > MAX_PASSAGE_LENGTH) {
      setAttachmentNotice(`Select a nonblank passage of at most ${String(MAX_PASSAGE_LENGTH)} characters.`);
      return;
    }
    onAttachPassage({ bindingId: page.bindingId, sourceRevision: page.sourceRevision, passage });
    setAttachmentNotice("Selection copied to the Pi draft. Nothing was sent.");
  }

  return (
    <section aria-labelledby="saved-page-heading">
      <h3 id="saved-page-heading">Saved native page text</h3>
      <form onSubmit={(event) => void view(event)}>
        <label htmlFor="saved-page-number">Physical PDF page</label>
        <input id="saved-page-number" type="number" min={1} max={MAX_PHYSICAL_PAGE_NUMBER} required value={number}
          onChange={(event) => setNumber(event.currentTarget.value)} />
        <button type="submit" disabled={loading}>Open saved page</button>
      </form>
      {loading ? <p role="status">Reading saved page…</p> : null}
      {error ? <p role="alert">{error}</p> : null}
      {page ? (
        <article aria-label="Saved physical page">
          <h4>Physical page {page.pageNumber}</h4>
          {page.printedPageLabel ? <p>Printed label: {page.printedPageLabel}</p> : null}
          <p>Native extraction, not reviewed reading order or a clean transcript.</p>
          <label htmlFor="saved-page-text">Exact saved text</label>
          <textarea id="saved-page-text" rows={10} readOnly value={page.text} ref={text} />
          {onAttachPassage ? <button type="button" onClick={attach}>Use selection in Pi draft</button> : null}
          {attachmentNotice ? <p role="status">{attachmentNotice}</p> : null}
          {page.layout ? (
            <>
              <h5>Automatic layout (unreviewed)</h5>
              <p>{layoutLabels[page.layout.classification]}</p>
              {page.layout.warnings.length === 0 ? <p>No layout warnings saved for this page.</p> : (
                <ul>{page.layout.warnings.map((warning, index) => (
                  <li key={`${warning.code}:${String(index)}`}>
                    {warning.message}{warning.suggestedRecovery ? ` ${warning.suggestedRecovery}` : ""}
                  </li>
                ))}</ul>
              )}
            </>
          ) : <p>No layout saved for this page.</p>}
        </article>
      ) : null}
    </section>
  );
}
