import { useRef, useState, type FormEvent } from "react";

import type {
  BibliographyProcessingResult,
  BibliographyProcessor,
} from "./bibliography-processing.js";

export interface BibliographyWorkspaceProps {
  readonly processor: BibliographyProcessor;
  readonly initialRepositoryId?: string;
  readonly initialSourcePath?: string;
}

export function BibliographyWorkspace({
  processor,
  initialRepositoryId = "",
  initialSourcePath = "bibliography/references.bib",
}: BibliographyWorkspaceProps) {
  const [repositoryId, setRepositoryId] = useState(initialRepositoryId);
  const [sourcePath, setSourcePath] = useState(initialSourcePath);
  const [sourceRevision, setSourceRevision] = useState("");
  const [bibliographyText, setBibliographyText] = useState("");
  const [result, setResult] = useState<BibliographyProcessingResult | null>(
    null,
  );
  const [error, setError] = useState<string | null>(null);
  const [processing, setProcessing] = useState(false);
  const [readingFile, setReadingFile] = useState(false);
  const submissionGeneration = useRef(0);
  const fileGeneration = useRef(0);

  function invalidateDisplayedResult() {
    setResult(null);
    setError(null);
  }

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const generation = ++submissionGeneration.current;
    setProcessing(true);
    setResult(null);
    setError(null);
    try {
      const processed = await processor.process({
        repository_id: repositoryId,
        source_path: sourcePath,
        source_revision: sourceRevision || null,
        bibliography_text: bibliographyText,
      });
      if (generation === submissionGeneration.current) {
        setResult(processed);
      }
    } catch (reason: unknown) {
      if (generation === submissionGeneration.current) {
        setResult(null);
        setError(
          reason instanceof Error
            ? reason.message
            : "Bibliography processing failed",
        );
      }
    } finally {
      if (generation === submissionGeneration.current) {
        setProcessing(false);
      }
    }
  }

  async function selectFile(file: File | undefined) {
    const generation = ++fileGeneration.current;
    setResult(null);
    setError(null);
    if (file === undefined) {
      setReadingFile(false);
      return;
    }
    setReadingFile(true);
    try {
      const selectedBytes = await readFileBytes(file);
      const text = new TextDecoder("utf-8", {
        fatal: true,
        ignoreBOM: true,
      }).decode(selectedBytes);
      const roundTripped = new TextEncoder().encode(text);
      if (!equalBytes(selectedBytes, roundTripped)) {
        throw new Error("Bibliography file must be exact UTF-8 text");
      }
      if (generation === fileGeneration.current) {
        setBibliographyText(text);
      }
    } catch {
      if (generation === fileGeneration.current) {
        setBibliographyText("");
        setError("Bibliography file must be exact UTF-8 text");
      }
    } finally {
      if (generation === fileGeneration.current) {
        setReadingFile(false);
      }
    }
  }

  return (
    <section aria-labelledby="bibliography-workspace-heading">
      <h2 id="bibliography-workspace-heading">Bibliography processing</h2>
      <p>
        Observe exact submitted bytes and preview noncanonical candidates
        without applying repository changes. Repository, path, and revision
        context is asserted by the operator and is not repository verification.
      </p>
      <form onSubmit={(event) => void submit(event)}>
        <label>
          Asserted repository
          <input
            disabled={processing}
            required
            value={repositoryId}
            onChange={(event) => {
              invalidateDisplayedResult();
              setRepositoryId(event.currentTarget.value);
            }}
          />
        </label>
        <label>
          Asserted source revision
          <input
            disabled={processing}
            value={sourceRevision}
            onChange={(event) => {
              invalidateDisplayedResult();
              setSourceRevision(event.currentTarget.value);
            }}
          />
        </label>
        <label>
          Asserted source path
          <input
            disabled={processing}
            required
            value={sourcePath}
            onChange={(event) => {
              invalidateDisplayedResult();
              setSourcePath(event.currentTarget.value);
            }}
          />
        </label>
        <label>
          Bibliography file
          <input
            accept=".bib,text/plain"
            disabled={processing}
            type="file"
            onChange={(event) =>
              void selectFile(event.currentTarget.files?.[0])
            }
          />
        </label>
        <label>
          Bibliography content
          <textarea
            disabled={processing || readingFile}
            required
            rows={12}
            value={bibliographyText}
            onChange={(event) => {
              invalidateDisplayedResult();
              setBibliographyText(event.currentTarget.value);
            }}
          />
        </label>
        <button disabled={processing || readingFile} type="submit">
          {processing
            ? "Processing…"
            : readingFile
              ? "Reading file…"
              : "Process bibliography"}
        </button>
      </form>
      {error === null ? null : <p role="alert">{error}</p>}
      {result === null ? null : <BibliographyResult result={result} />}
    </section>
  );
}

function BibliographyResult({
  result,
}: {
  readonly result: BibliographyProcessingResult;
}) {
  return (
    <section aria-labelledby="bibliography-result-heading">
      <h3 id="bibliography-result-heading">Processing result</h3>
      <dl>
        <dt>Asserted repository</dt>
        <dd>{result.repository_id}</dd>
        <dt>Asserted source path</dt>
        <dd>{result.source_path}</dd>
        <dt>Asserted source revision</dt>
        <dd>{result.source_revision ?? "Not supplied"}</dd>
        <dt>Submitted content digest</dt>
        <dd>
          <code>{result.bibliography_sha256}</code>
        </dd>
        <dt>Entries</dt>
        <dd>{result.entries.items.length}</dd>
      </dl>
      {result.diagnostics.items.length === 0 ? (
        <p>No review diagnostics.</p>
      ) : (
        <section aria-labelledby="bibliography-diagnostics-heading">
          <h4 id="bibliography-diagnostics-heading">Review diagnostics</h4>
          <ul>
            {result.diagnostics.items.map((diagnostic) => (
              <li key={`${diagnostic.entry_index}-${diagnostic.code}`}>
                <strong>{diagnostic.citekey}</strong>: {diagnostic.message}
              </li>
            ))}
          </ul>
        </section>
      )}
      <table>
        <caption>Observed bibliography candidates</caption>
        <thead>
          <tr>
            <th scope="col">Citekey</th>
            <th scope="col">Title</th>
            <th scope="col">Year</th>
            <th scope="col">Identifiers</th>
            <th scope="col">Status</th>
          </tr>
        </thead>
        <tbody>
          {result.entries.items.map((entry) => {
            const identifiers = [
              ["DOI", entry.doi],
              ["ISBN", entry.isbn],
              ["URL", entry.url],
              ["E-print", entry.eprint],
            ].filter((item): item is [string, string] => item[1] !== null);
            return (
              <tr key={entry.candidate_id}>
                <th scope="row">{entry.citekey}</th>
                <td>{entry.title ?? "Not observed"}</td>
                <td>{entry.year ?? "Not observed"}</td>
                <td>
                  {identifiers.length === 0 ? (
                    "Not observed"
                  ) : (
                    <ul>
                      {identifiers.map(([label, value]) => (
                        <li key={label}>
                          {label}: {value}
                        </li>
                      ))}
                    </ul>
                  )}
                </td>
                <td>{entry.status}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </section>
  );
}

async function readFileBytes(file: File): Promise<Uint8Array> {
  if (typeof file.arrayBuffer === "function") {
    return new Uint8Array(await file.arrayBuffer());
  }
  return await new Promise<Uint8Array>((resolve, reject) => {
    const reader = new FileReader();
    reader.onerror = () => reject(new Error("bibliography file read failed"));
    reader.onload = () => {
      if (!(reader.result instanceof ArrayBuffer)) {
        reject(new Error("bibliography file read returned invalid bytes"));
        return;
      }
      resolve(new Uint8Array(reader.result));
    };
    reader.readAsArrayBuffer(file);
  });
}

function equalBytes(left: Uint8Array, right: Uint8Array): boolean {
  return (
    left.byteLength === right.byteLength &&
    left.every((value, index) => value === right[index])
  );
}
