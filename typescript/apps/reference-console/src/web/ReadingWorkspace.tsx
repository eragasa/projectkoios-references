import { useState, type FormEvent } from "react";

import {
  failureMessage, failureOutcome, openReading, previewReading,
  type PreviewView, type ReadingView,
} from "./reading-transport.js";

export function ReadingWorkspace() {
  const [view, setView] = useState<ReadingView>();
  const [preview, setPreview] = useState<PreviewView>();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [selected, setSelected] = useState(0);

  function clear() {
    setView(undefined);
    setPreview(undefined);
    setSelected(0);
    setError("");
  }

  async function open() {
    clear();
    setBusy(true);
    try {
      setView(await openReading());
    } catch (reason) {
      setError(failureMessage(reason));
    } finally {
      setBusy(false);
    }
  }

  async function compose(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!view || busy || !selected || selected > 256) return;
    const form = new FormData(event.currentTarget);
    setBusy(true);
    setPreview(undefined);
    setError("");
    try {
      setPreview(await previewReading(view.opening, form));
    } catch (reason) {
      // A stale or unavailable opening cannot remain on screen as current.
      const outcome = failureOutcome(reason);
      if (!outcome.retainDraft) clear();
      setError(outcome.message);
    } finally {
      setBusy(false);
    }
  }

  return <main className="reading">
    <p className="eyebrow">References console · Local only</p>
    <h1>Reading workspace</h1>
    <p>Inspect the configured transcript and preview your own text. Nothing is saved or sent to a provider.</p>
    <button type="button" disabled={busy} onClick={view ? clear : () => void open()}>
      {view ? "Close and clear draft" : "Open transcript"}
    </button>
    {busy && <p role="status">Checking the exact opening…</p>}
    {error && <p role="alert">{error}</p>}
    {view && <div className="reading-columns">
      <section aria-labelledby="transcript-heading">
        <h2 id="transcript-heading">Source transcript (incomplete)</h2>
        <p>Page headings help you navigate. They do not establish the source’s structure or verify the text.</p>
        <dl>
          <dt>Source ID</dt><dd>{view.source}</dd>
          <dt>Transcript ID</dt><dd>{view.transcript}</dd>
        </dl>
        <h3>Limitations</h3>
        {view.limitations.length ? <ul>{view.limitations.map((item, index) =>
          <li key={index}>{item}</li>)}</ul> : <p>No limitations supplied.</p>}
        <iframe title="Rendered transcript" sandbox="" referrerPolicy="no-referrer" srcDoc={view.html} />
      </section>
      <section aria-labelledby="draft-heading">
        <h2 id="draft-heading">Your draft</h2>
        <form autoComplete="off" spellCheck={false} onSubmit={(event) => void compose(event)}
          onChange={(event) => {
            setPreview(undefined);
            setError("");
            setSelected(new FormData(event.currentTarget).getAll("position").length);
          }}>
          <fieldset disabled={busy}>
            <legend>Source spans · select 1–256</legend>
            <div className="reading-spans">
              {view.spans.map((span, index) => <label className="permission-check" key={span}>
                <input name="position" type="checkbox" value={index + 1} />
                <span>{index + 1}. {span}</span>
              </label>)}
            </div>
            <p aria-live="polite">{selected} selected · submitted in source order</p>
          </fieldset>
          <fieldset disabled={busy}>
            <legend>Note details</legend>
            <label>Printed section (e.g. 2.9)<input name="section" required maxLength={8} pattern="[1-9][0-9]?(\.[1-9][0-9]?){0,2}" /></label>
            <label>Pages read (as entered)<input name="pages" required maxLength={512} /></label>
            <label>Coverage of selected spans (as entered)<input name="coverage" required maxLength={512} /></label>
            <label>Note title<input name="title" required maxLength={256} /></label>
            <label>Draft text<textarea name="draft" rows={6} required maxLength={16000} spellCheck={false} /></label>
          </fieldset>
          <button type="submit" disabled={busy || !selected || selected > 256}>Preview note</button>
        </form>
        {preview && <div aria-live="polite">
          <h3>Unwritten preview</h3>
          <p>{preview.filename} · Not saved. No authorship, review or acceptance is implied.</p>
          <p>The reading scope and coverage labels are formatted automatically from your entries. Your draft follows them.</p>
          <iframe title="Rendered note preview" sandbox="" referrerPolicy="no-referrer" srcDoc={preview.html} />
        </div>}
      </section>
    </div>}
  </main>;
}
