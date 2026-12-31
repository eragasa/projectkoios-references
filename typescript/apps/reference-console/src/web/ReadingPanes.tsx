import { useLayoutEffect, useRef, useState, type ReactNode, type RefObject } from "react";

import type { PreviewView, ReadingView } from "./reading-transport.js";

interface ReadingPanesProps {
  readonly view: ReadingView;
  readonly draft: RefObject<HTMLTextAreaElement | null>;
  readonly children: ReactNode;
  readonly busy: boolean;
  readonly rejected: boolean;
  readonly preview: PreviewView | undefined;
}

export function ReadingPanes({ view, draft, children, busy, rejected, preview }: ReadingPanesProps) {
  const heading = useRef<HTMLHeadingElement>(null);
  const source = useRef<HTMLElement>(null);
  const toggle = useRef<HTMLButtonElement>(null);
  const transcriptFrame = useRef<HTMLIFrameElement>(null);
  const previewFrame = useRef<HTMLIFrameElement>(null);
  const returning = useRef(false);
  const [focused, setFocused] = useState(false);
  const [visited, setVisited] = useState(false);

  useLayoutEffect(() => {
    // Announce the opening, with layout tools just behind the heading in tab order.
    if (document.activeElement === document.body) heading.current?.focus({ preventScroll: true });
  }, []);

  function returnToSource() {
    heading.current?.focus({ preventScroll: true });
    source.current?.scrollIntoView?.({ block: "start", behavior: "instant" });
  }

  function enterDocument(frame: HTMLIFrameElement | null) {
    // Only an explicit request transfers focus. Keys inside the opaque
    // document cannot be handled by the host, including Escape.
    frame?.focus({ preventScroll: true });
    frame?.scrollIntoView({ block: "nearest", behavior: "instant" });
  }

  function write() {
    const field = draft.current;
    if (!field || field.disabled) return;
    field.focus({ preventScroll: true });
    field.scrollIntoView?.({ block: "center", behavior: "instant" });
  }

  useLayoutEffect(() => {
    if (focused) {
      source.current?.scrollIntoView?.({ block: "start", behavior: "instant" });
    } else if (returning.current) {
      returning.current = false;
      write();
    }
  }, [focused]);

  function returnToDraft() {
    if (!focused) return write();
    // The same field must be visible again before focus can return to it.
    returning.current = true;
    setFocused(false);
  }

  return <div className="reading-columns" data-focus={focused} onKeyDown={(event) => {
    if (focused && event.key === "Escape") {
      setFocused(false);
      toggle.current?.focus();
    }
  }}>
    <section className="reading-source" ref={source} aria-labelledby="transcript-heading">
      <div className="reading-tools">
        <button type="button" ref={toggle} aria-controls="reading-draft" onClick={() => setFocused(!focused)}>
          {focused ? "Exit focus" : "Focus on source"}
        </button>
        <button type="button" className="reading-jump" disabled={busy} onClick={returnToDraft}>
          {visited ? "Return to draft" : "Write draft"}
        </button>
      </div>
      <h2 id="transcript-heading" ref={heading} tabIndex={-1}>Source transcript <span>(incomplete)</span></h2>
      {focused && <div className="reading-tools">
        <p className="reading-hint" id="transcript-keys">
          Page Down scrolls the transcript. Shift+Tab returns to Read transcript.
          Then press Escape to exit focus or Shift+Tab again for the draft shortcut when available.
        </p>
        <button type="button" aria-describedby="transcript-keys" onClick={() => enterDocument(transcriptFrame.current)}>
          Read transcript
        </button>
      </div>}
      <iframe ref={transcriptFrame} title="Rendered transcript" sandbox="" referrerPolicy="no-referrer" srcDoc={view.html} />
      {focused && <p className="reading-hint" aria-live="polite">
        {busy ? "Checking the exact opening…" : rejected ? "Check your draft after exiting focus." :
          preview ? "Unwritten preview available in your draft." : "Your draft stays in memory."}
      </p>}
      <p className="reading-hint">Page headings help you navigate. They do not establish the source’s structure or verify the text.</p>
      <div className="reading-limits">
        <h3>Limitations</h3>
        {view.limitations.length ? <ul>{view.limitations.map((item, index) =>
          <li key={index}>{item}</li>)}</ul> : <p>No limitations supplied.</p>}
      </div>
      <dl>
        <dt>Source ID</dt><dd>{view.source}</dd>
        <dt>Transcript ID</dt><dd>{view.transcript}</dd>
      </dl>
    </section>
    <section id="reading-draft" className="reading-editor" hidden={focused} aria-labelledby="draft-heading"
      onFocusCapture={({ target }) => { if (target === draft.current) setVisited(true); }}>
      {children}
      <div className="reading-return">
        <button type="button" onClick={returnToSource}>Return to source</button>
      </div>
      {preview && <div className="reading-preview" aria-live="polite">
        <h3>Unwritten preview</h3>
        <p>{preview.filename} · Not saved. No authorship, review or acceptance is implied.</p>
        <p>The reading scope and coverage labels are formatted automatically from your entries. Your draft follows them.</p>
        <p className="reading-hint" id="preview-keys">
          Page Down scrolls the preview. Shift+Tab returns to Read preview. Shift+Tab again for Back to draft.
        </p>
        <div className="reading-tools">
          <button type="button" onClick={write}>Back to draft</button>
          <button type="button" aria-describedby="preview-keys" onClick={() => enterDocument(previewFrame.current)}>
            Read preview
          </button>
        </div>
        <iframe ref={previewFrame} title="Rendered note preview" sandbox="" referrerPolicy="no-referrer" srcDoc={preview.html} />
      </div>}
    </section>
  </div>;
}
