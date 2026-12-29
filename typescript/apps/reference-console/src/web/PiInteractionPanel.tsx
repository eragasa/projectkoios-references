import { type FormEvent, useEffect, useState } from "react";

import {
  HttpPiInteractionClient,
  type PiConfiguration,
  type PiInteractionClient,
  type PiInteractionRequest,
} from "@projectkoios/references-workspace/console/pi-interaction";
import {
  MAX_PASSAGE_LENGTH,
  MAX_SOURCE_REVISION_LENGTH,
  type SelectedPassage,
} from "@projectkoios/references-workspace/console/passage-selection";
import {
  loadBindingChoices,
  type BindingChoice,
} from "@projectkoios/references-workspace/console/processing-transport";

const defaultClient = new HttpPiInteractionClient();

interface PiInteractionPanelProps {
  readonly attachedPassage?: SelectedPassage | null;
  readonly client?: PiInteractionClient;
  readonly loadBindings?: (signal: AbortSignal) => Promise<readonly BindingChoice[]>;
}

export function PiInteractionPanel({
  attachedPassage = null,
  client = defaultClient,
  loadBindings = loadBindingChoices,
}: PiInteractionPanelProps) {
  const [configuration, setConfiguration] = useState<PiConfiguration | null | undefined>(undefined);
  const [bindings, setBindings] = useState<readonly BindingChoice[] | null | undefined>(undefined);
  const [bindingId, setBindingId] = useState(attachedPassage?.bindingId ?? "");
  const [sourceRevision, setSourceRevision] = useState(attachedPassage?.sourceRevision ?? "");
  const [passage, setPassage] = useState(attachedPassage?.passage ?? "");
  const [question, setQuestion] = useState("");
  const [permission, setPermission] = useState(false);
  const [submission, setSubmission] = useState<
    "idle" | "submitting" | "accepted" | "running" | "complete" | "failed"
  >("idle");
  const [acceptedRequestId, setAcceptedRequestId] = useState<string | null>(null);
  const [response, setResponse] = useState<string | null>(null);
  const [previousAttachment, setPreviousAttachment] = useState(attachedPassage);
  if (previousAttachment !== attachedPassage) {
    setPreviousAttachment(attachedPassage);
    if (attachedPassage) {
      setBindingId(attachedPassage.bindingId);
      setSourceRevision(attachedPassage.sourceRevision);
      setPassage(attachedPassage.passage);
      setPermission(false);
    }
  }

  useEffect(() => {
    const request = new AbortController();
    void Promise.all([
      client.loadConfiguration(request.signal),
      loadBindings(request.signal),
    ]).then(([nextConfiguration, nextBindings]) => {
      setConfiguration(nextConfiguration);
      setBindings(nextBindings);
    }).catch(() => {
      if (!request.signal.aborted) {
        setConfiguration(null);
        setBindings(null);
      }
    });
    return () => request.abort();
  }, [client, loadBindings]);

  useEffect(() => {
    if (acceptedRequestId === null) return undefined;
    const request = new AbortController();
    let timer: ReturnType<typeof setTimeout> | undefined;
    const poll = async () => {
      try {
        const status = await client.loadStatus(acceptedRequestId, request.signal);
        if (request.signal.aborted) return;
        setSubmission(status.state);
        setResponse(status.response);
        if (status.state === "accepted" || status.state === "running") {
          timer = setTimeout(() => void poll(), 250);
        }
      } catch {
        if (!request.signal.aborted) setSubmission("failed");
      }
    };
    void poll();
    return () => {
      request.abort();
      if (timer !== undefined) clearTimeout(timer);
    };
  }, [acceptedRequestId, client]);

  const selectedBinding = bindings?.find((value) => value.bindingId === bindingId);
  const canSubmit = Boolean(
    configuration?.available &&
    configuration.privateSourceTextAllowed &&
    bindingId &&
    sourceRevision.trim() &&
    passage.trim() &&
    question.trim() &&
    permission &&
    submission !== "submitting",
  );

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!canSubmit) return;
    const request: PiInteractionRequest = {
      question: question.trim(),
      selectedPassage: {
        bindingId,
        sourceRevision: sourceRevision.trim(),
        passage,
      },
      sharePrivateSourceText: true,
    };
    setSubmission("submitting");
    setPermission(false);
    setAcceptedRequestId(null);
    setResponse(null);
    try {
      const accepted = await client.submit(request);
      setAcceptedRequestId(accepted.requestId);
      setSubmission("accepted");
    } catch {
      setSubmission("failed");
    }
  }

  return (
    <section aria-labelledby="pi-interaction">
      <h2 id="pi-interaction">Ask Pi about a passage</h2>
      <p>
        Attach only the passage shown below. Pi may use permitted References and
        Ingestion tools, while processing progress remains in the ingestion panel.
      </p>
      {configuration === undefined || bindings === undefined ? <p>Loading Pi configuration…</p> : null}
      {configuration === null || bindings === null ? <p role="alert">Pi configuration is unavailable.</p> : null}
      {configuration && !configuration.available ? <p>Pi is not configured for this console.</p> : null}
      {configuration?.available ? (
        <form onSubmit={(event) => void submit(event)}>
          <p>
            Configured model: <strong>{configuration.modelLabel}</strong>
          </p>
          {!configuration.privateSourceTextAllowed ? (
            <p role="alert">The configured model is not approved to receive private source text.</p>
          ) : null}
          <label htmlFor="pi-binding">
            Reference
            <select id="pi-binding" value={bindingId} onChange={(event) => {
              setBindingId(event.currentTarget.value);
              setPermission(false);
            }}>
              <option value="">Choose a bound reference</option>
              {bindings?.map(({ bindingId: value, label }) => <option key={value} value={value}>{label}</option>)}
            </select>
          </label>
          <label htmlFor="pi-source-revision">
            Selected source revision
            <input
              id="pi-source-revision"
              maxLength={MAX_SOURCE_REVISION_LENGTH}
              value={sourceRevision}
              onChange={(event) => {
                setSourceRevision(event.currentTarget.value);
                setPermission(false);
              }}
            />
          </label>
          <label htmlFor="pi-passage">
            Selected passage
            <textarea
              id="pi-passage"
              maxLength={MAX_PASSAGE_LENGTH}
              rows={8}
              value={passage}
              onChange={(event) => {
                setPassage(event.currentTarget.value);
                setPermission(false);
              }}
            />
          </label>
          {bindingId && sourceRevision.trim() && passage ? (
            <aside aria-label="Passage attachment preview" className="passage-preview">
              <h3>Passage attached to Pi</h3>
              <dl>
                <dt>Reference</dt><dd>{selectedBinding?.label ?? bindingId}</dd>
                <dt>Revision</dt><dd>{sourceRevision.trim()}</dd>
              </dl>
              <pre>{passage}</pre>
            </aside>
          ) : null}
          <label htmlFor="pi-question">
            Question or permitted action
            <textarea
              id="pi-question"
              maxLength={4_000}
              rows={4}
              value={question}
              onChange={(event) => setQuestion(event.currentTarget.value)}
            />
          </label>
          <label className="permission-check" htmlFor="pi-private-text-permission">
            <input
              id="pi-private-text-permission"
              type="checkbox"
              checked={permission}
              onChange={(event) => setPermission(event.currentTarget.checked)}
            />
            I permit the configured model to receive this exact selected passage.
          </label>
          <button type="submit" disabled={!canSubmit}>
            {submission === "submitting" ? "Sending…" : "Send to Pi"}
          </button>
          {submission === "accepted" || submission === "running" ? (
            <p role="status">Pi is working on request {acceptedRequestId}. Closing this panel does not stop independently started processing.</p>
          ) : null}
          {submission === "complete" && response !== null ? (
            <article aria-label="Pi response" className="pi-response">
              <h3>Pi response</h3>
              <pre>{response}</pre>
            </article>
          ) : null}
          {submission === "failed" ? <p role="alert">Pi could not complete the request.</p> : null}
        </form>
      ) : null}
    </section>
  );
}
