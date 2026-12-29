import { Fragment, useEffect, useState } from "react";

import type { SelectedPassage } from "@projectkoios/references-workspace/console/passage-selection";

import {
  followProcessing,
  loadBindingChoices,
  type BindingChoice,
  type ProcessingStatus,
} from "@projectkoios/references-workspace/console/processing-transport";

import { SavedPageViewer } from "./SavedPageViewer.js";

const stages = {
  verifying_source: "Verifying PDF",
  extracting: "Extracting page text",
  layout: "Analyzing page layout",
  equations: "Detecting equation candidates",
  complete: "Deterministic processing complete",
};

function ActivityForBinding({ bindingId }: { readonly bindingId: string }) {
  const [status, setStatus] = useState<ProcessingStatus | null | undefined>(undefined);
  useEffect(() => followProcessing(bindingId, setStatus), [bindingId]);

  return (
    <div role="status">
      {status === undefined ? <p>Connecting to processing updates…</p> : null}
      {status === null ? <p>Processing updates unavailable.</p> : null}
      {status?.state === "not_started" ? <p>No saved processing run.</p> : null}
      {status?.stage ? (
        <>
          <p>
            <strong>{status.state === "failed" ? "Failed: " : ""}{stages[status.stage]}</strong>
            {status.updatedAt ? <> · Last saved <time dateTime={status.updatedAt}>{new Date(status.updatedAt).toLocaleString()}</time></> : null}
          </p>
          <ul>
            {status.extractedPages !== null ? (
              <li>{status.extractedPages} {status.extractedPages === 1 ? "page" : "pages"} extracted</li>
            ) : null}
            {status.layoutPages !== null ? <li>Layout checked on {status.layoutPages} pages; {status.ambiguousPages} ambiguous</li> : null}
            {status.equationCandidates !== null ? (
              <li>{status.equationCandidates} equation {status.equationCandidates === 1 ? "candidate" : "candidates"}</li>
            ) : null}
          </ul>
          <p>These results are automatic and unreviewed. They are not a clean transcript.</p>
        </>
      ) : null}
    </div>
  );
}

export function IngestionActivity({ onAttachPassage }: {
  readonly onAttachPassage?: (passage: SelectedPassage) => void;
} = {}) {
  const [choices, setChoices] = useState<readonly BindingChoice[] | null | undefined>(undefined);
  const [selected, setSelected] = useState("");
  useEffect(() => {
    const request = new AbortController();
    void loadBindingChoices(request.signal).then(setChoices).catch(() => {
      if (!request.signal.aborted) setChoices(null);
    });
    return () => request.abort();
  }, []);

  return (
    <section aria-labelledby="ingestion-activity">
      <h2 id="ingestion-activity">Ingestion activity</h2>
      {choices === undefined ? <p>Loading bound references…</p> : null}
      {choices === null ? <p>No local reference collection is available.</p> : null}
      {choices?.length === 0 ? <p>This collection has no bound references.</p> : null}
      {choices?.length ? (
        <>
          <label htmlFor="processing-binding">Reference</label>{" "}
          <select id="processing-binding" value={selected} onChange={(event) => setSelected(event.currentTarget.value)}>
            <option value="">Choose a bound reference</option>
            {choices.map(({ bindingId, label }) => <option key={bindingId} value={bindingId}>{label}</option>)}
          </select>
          {selected ? (
            <Fragment key={selected}>
              <ActivityForBinding bindingId={selected} />
              <SavedPageViewer bindingId={selected} onAttachPassage={onAttachPassage} />
            </Fragment>
          ) : null}
        </>
      ) : null}
    </section>
  );
}
