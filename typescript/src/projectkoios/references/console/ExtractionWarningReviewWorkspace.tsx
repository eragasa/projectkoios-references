import { useEffect, useMemo, useRef, useState } from "react";

import {
  parseExtractionWarningReviewQueueFile,
  verifyReviewPdf,
  type ExtractionWarningCode,
  type ExtractionWarningReviewProposal,
  type ExtractionWarningReviewQueue,
  type WarningReviewDisposition,
} from "./extraction-warning-review.js";

const PAGE_SIZE = 50;
const DISPOSITIONS: readonly Exclude<
  WarningReviewDisposition,
  "unreviewed"
>[] = [
  "no-action-content-readable",
  "rendered-page-review-required",
  "bounded-ocr-required",
  "intentional-low-text-page",
];

type ReviewFilter = "all" | ExtractionWarningCode;

type DecisionState = Readonly<{
  disposition: WarningReviewDisposition;
  note: string;
}>;

export interface ExtractionWarningReviewWorkspaceProps {
  readonly digestPdf?: (bytes: Uint8Array) => Promise<string>;
  readonly onExport?: (proposal: ExtractionWarningReviewProposal) => void;
}

export function ExtractionWarningReviewWorkspace({
  digestPdf,
  onExport,
}: ExtractionWarningReviewWorkspaceProps) {
  const [queue, setQueue] = useState<ExtractionWarningReviewQueue | null>(null);
  const [queueError, setQueueError] = useState<string | null>(null);
  const [pdfError, setPdfError] = useState<string | null>(null);
  const [pdfUrl, setPdfUrl] = useState<string | null>(null);
  const [readingQueue, setReadingQueue] = useState(false);
  const [verifyingPdf, setVerifyingPdf] = useState(false);
  const [filter, setFilter] = useState<ReviewFilter>("pdf.low_text_density");
  const [listPage, setListPage] = useState(0);
  const [selectedWarningId, setSelectedWarningId] = useState<string | null>(
    null,
  );
  const [decisions, setDecisions] = useState<
    Readonly<Record<string, DecisionState>>
  >({});
  const [reviewerId, setReviewerId] = useState("");
  const [bulkDisposition, setBulkDisposition] =
    useState<WarningReviewDisposition>("unreviewed");
  const [bulkNote, setBulkNote] = useState("");
  const [bulkMessage, setBulkMessage] = useState<string | null>(null);
  const [exportError, setExportError] = useState<string | null>(null);
  const queueGeneration = useRef(0);
  const pdfGeneration = useRef(0);

  useEffect(
    () => () => {
      if (pdfUrl !== null) URL.revokeObjectURL(pdfUrl);
    },
    [pdfUrl],
  );

  const filteredRecords = useMemo(() => {
    if (queue === null) return [];
    return queue.records.filter(
      (record) => filter === "all" || record.code === filter,
    );
  }, [filter, queue]);
  const listPageCount = Math.max(1, Math.ceil(filteredRecords.length / PAGE_SIZE));
  const visibleRecords = filteredRecords.slice(
    listPage * PAGE_SIZE,
    (listPage + 1) * PAGE_SIZE,
  );
  const selectedRecord =
    queue?.records.find((record) => record.warning_id === selectedWarningId) ??
    null;
  const selectedDecision =
    selectedRecord === null
      ? null
      : (decisions[selectedRecord.warning_id] ?? {
          disposition: "unreviewed",
          note: "",
        });

  async function selectQueue(file: File | undefined) {
    const generation = ++queueGeneration.current;
    setQueue(null);
    setQueueError(null);
    setPdfError(null);
    setPdfUrl(null);
    setSelectedWarningId(null);
    setDecisions({});
    setBulkDisposition("unreviewed");
    setBulkNote("");
    setBulkMessage(null);
    setExportError(null);
    if (file === undefined) {
      setReadingQueue(false);
      return;
    }
    setReadingQueue(true);
    try {
      const parsed = await parseExtractionWarningReviewQueueFile(file);
      if (generation === queueGeneration.current) {
        setQueue(parsed);
        setSelectedWarningId(
          parsed.records.find(
            (record) => record.code === "pdf.low_text_density",
          )?.warning_id ?? parsed.records[0]?.warning_id ?? null,
        );
      }
    } catch (reason: unknown) {
      if (generation === queueGeneration.current) {
        setQueueError(message(reason, "Warning review queue is invalid"));
      }
    } finally {
      if (generation === queueGeneration.current) setReadingQueue(false);
    }
  }

  async function selectPdf(file: File | undefined) {
    const generation = ++pdfGeneration.current;
    setPdfError(null);
    setPdfUrl(null);
    if (file === undefined || queue === null) {
      setVerifyingPdf(false);
      return;
    }
    setVerifyingPdf(true);
    try {
      await verifyReviewPdf(file, queue.source_blob_id, digestPdf);
      if (generation === pdfGeneration.current) {
        setPdfUrl(URL.createObjectURL(file));
      }
    } catch (reason: unknown) {
      if (generation === pdfGeneration.current) {
        setPdfError(message(reason, "PDF verification failed"));
      }
    } finally {
      if (generation === pdfGeneration.current) setVerifyingPdf(false);
    }
  }

  function changeFilter(value: ReviewFilter) {
    setFilter(value);
    setListPage(0);
    setBulkDisposition("unreviewed");
    setBulkNote("");
    setBulkMessage(null);
    const first = queue?.records.find(
      (record) => value === "all" || record.code === value,
    );
    setSelectedWarningId(first?.warning_id ?? null);
  }

  function updateDecision(
    warningId: string,
    update: Partial<DecisionState>,
  ) {
    setDecisions((current) => ({
      ...current,
      [warningId]: {
        disposition: current[warningId]?.disposition ?? "unreviewed",
        note: current[warningId]?.note ?? "",
        ...update,
      },
    }));
    setExportError(null);
  }

  function applyBulkDisposition() {
    if (
      bulkDisposition === "unreviewed" ||
      filteredRecords.length === 0 ||
      filter === "all"
    ) {
      return;
    }
    setDecisions((current) => {
      const updated: Record<string, DecisionState> = { ...current };
      for (const record of filteredRecords) {
        updated[record.warning_id] = {
          disposition: bulkDisposition,
          note: bulkNote,
        };
      }
      return updated;
    });
    setBulkMessage(
      `Applied ${bulkDisposition} to ${filteredRecords.length} filtered warnings.`,
    );
    setExportError(null);
  }

  function moveSelection(offset: -1 | 1) {
    if (selectedRecord === null) return;
    const index = filteredRecords.findIndex(
      (record) => record.warning_id === selectedRecord.warning_id,
    );
    const next = filteredRecords[index + offset];
    if (next !== undefined) {
      setSelectedWarningId(next.warning_id);
      setListPage(Math.floor((index + offset) / PAGE_SIZE));
    }
  }

  function exportProposal() {
    if (queue === null) return;
    if (!reviewerId.trim()) {
      setExportError("Reviewer identifier is required before export");
      return;
    }
    const reviewed = queue.records.flatMap((record) => {
      const decision = decisions[record.warning_id];
      if (decision === undefined || decision.disposition === "unreviewed") {
        return [];
      }
      return [
        {
          warning_id: record.warning_id,
          page_index: record.page_index,
          disposition: decision.disposition,
          note: decision.note.trim() || null,
        },
      ];
    });
    if (reviewed.length === 0) {
      setExportError("At least one reviewed warning is required before export");
      return;
    }
    const proposal: ExtractionWarningReviewProposal = {
      record_kind: "private-reference-extraction-warning-review-proposal",
      queue_id: queue.queue_id,
      source_blob_id: queue.source_blob_id,
      reviewer_id: reviewerId.trim(),
      authority: "operator-proposal-not-applied",
      decisions: reviewed,
    };
    if (onExport !== undefined) {
      onExport(proposal);
    } else {
      downloadProposal(proposal);
    }
    setExportError(null);
  }

  return (
    <section aria-labelledby="extraction-warning-review-heading">
      <h2 id="extraction-warning-review-heading">Extraction warning review</h2>
      <p>
        Review a private References warning queue against the exact local PDF.
        Files stay in this browser session and are not uploaded. Exported
        dispositions are operator proposals and are not automatically applied.
      </p>
      <div className="review-inputs">
        <label>
          Warning review queue
          <input
            accept="application/json,.json"
            type="file"
            onChange={(event) =>
              void selectQueue(event.currentTarget.files?.[0])
            }
          />
        </label>
        <label>
          Exact PDF
          <input
            accept="application/pdf,.pdf"
            disabled={queue === null || readingQueue}
            type="file"
            onChange={(event) =>
              void selectPdf(event.currentTarget.files?.[0])
            }
          />
        </label>
      </div>
      {readingQueue ? <p role="status">Reading warning queue…</p> : null}
      {verifyingPdf ? <p role="status">Verifying exact PDF bytes…</p> : null}
      {queueError === null ? null : <p role="alert">{queueError}</p>}
      {pdfError === null ? null : <p role="alert">{pdfError}</p>}
      {queue === null ? null : (
        <>
          <dl className="review-summary">
            <dt>Total warnings</dt>
            <dd>{queue.warning_count}</dd>
            <dt>Invalid geometry</dt>
            <dd>{queue.warning_code_counts["pdf.invalid_block_geometry"]}</dd>
            <dt>Low text density</dt>
            <dd>{queue.warning_code_counts["pdf.low_text_density"]}</dd>
            <dt>Pages with warnings</dt>
            <dd>{queue.pages_with_warnings}</dd>
            <dt>PDF verification</dt>
            <dd>{pdfUrl === null ? "Not verified" : "Exact bytes verified"}</dd>
          </dl>
          <div className="warning-review-layout">
            <section aria-labelledby="warning-list-heading">
              <h3 id="warning-list-heading">Warning queue</h3>
              <label>
                Warning type
                <select
                  value={filter}
                  onChange={(event) =>
                    changeFilter(event.currentTarget.value as ReviewFilter)
                  }
                >
                  <option value="pdf.low_text_density">Low text density</option>
                  <option value="pdf.invalid_block_geometry">
                    Invalid block geometry
                  </option>
                  <option value="all">All warnings</option>
                </select>
              </label>
              <p>
                Showing {visibleRecords.length} of {filteredRecords.length}
                warnings.
              </p>
              <fieldset>
                <legend>Bulk disposition for the current warning type</legend>
                <p>
                  Use only after reviewing representative pages. Bulk actions
                  are disabled for the combined all-warning view.
                </p>
                <label>
                  Bulk review disposition
                  <select
                    value={bulkDisposition}
                    onChange={(event) => {
                      setBulkDisposition(
                        event.currentTarget.value as WarningReviewDisposition,
                      );
                      setBulkMessage(null);
                    }}
                  >
                    <option value="unreviewed">Choose a disposition</option>
                    {DISPOSITIONS.map((value) => (
                      <option key={value} value={value}>
                        {value}
                      </option>
                    ))}
                  </select>
                </label>
                <label>
                  Shared private review note
                  <textarea
                    maxLength={2000}
                    rows={2}
                    value={bulkNote}
                    onChange={(event) => {
                      setBulkNote(event.currentTarget.value);
                      setBulkMessage(null);
                    }}
                  />
                </label>
                <button
                  disabled={
                    filter === "all" ||
                    bulkDisposition === "unreviewed" ||
                    filteredRecords.length === 0
                  }
                  type="button"
                  onClick={applyBulkDisposition}
                >
                  Apply to {filteredRecords.length} filtered warnings
                </button>
                {bulkMessage === null ? null : (
                  <p role="status">{bulkMessage}</p>
                )}
              </fieldset>
              <table>
                <caption>Warnings on list page {listPage + 1}</caption>
                <thead>
                  <tr>
                    <th scope="col">PDF page</th>
                    <th scope="col">Code</th>
                    <th scope="col">Review</th>
                  </tr>
                </thead>
                <tbody>
                  {visibleRecords.map((record) => (
                    <tr key={record.warning_id}>
                      <td>{record.page_index + 1}</td>
                      <td>{displayCode(record.code)}</td>
                      <td>
                        <button
                          aria-pressed={record.warning_id === selectedWarningId}
                          type="button"
                          onClick={() => setSelectedWarningId(record.warning_id)}
                        >
                          Review page {record.page_index + 1}
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
              <div className="pagination" aria-label="Warning list pages">
                <button
                  disabled={listPage === 0}
                  type="button"
                  onClick={() => setListPage((value) => value - 1)}
                >
                  Previous list page
                </button>
                <span>
                  {listPage + 1} / {listPageCount}
                </span>
                <button
                  disabled={listPage + 1 >= listPageCount}
                  type="button"
                  onClick={() => setListPage((value) => value + 1)}
                >
                  Next list page
                </button>
              </div>
            </section>
            <section aria-labelledby="selected-warning-heading">
              <h3 id="selected-warning-heading">Selected warning</h3>
              {selectedRecord === null || selectedDecision === null ? (
                <p>No warning selected.</p>
              ) : (
                <>
                  <dl>
                    <dt>Physical PDF page</dt>
                    <dd>{selectedRecord.page_index + 1}</dd>
                    <dt>Warning</dt>
                    <dd>{displayCode(selectedRecord.code)}</dd>
                    <dt>Geometry reason</dt>
                    <dd>{selectedRecord.geometry_reason ?? "Not applicable"}</dd>
                    <dt>Extracted characters</dt>
                    <dd>
                      {selectedRecord.character_count ?? "Not applicable"}
                    </dd>
                    <dt>Suggested recovery</dt>
                    <dd>{selectedRecord.suggested_recovery}</dd>
                  </dl>
                  <div className="pagination" aria-label="Selected warning navigation">
                    <button
                      type="button"
                      disabled={
                        filteredRecords[0]?.warning_id ===
                        selectedRecord.warning_id
                      }
                      onClick={() => moveSelection(-1)}
                    >
                      Previous warning
                    </button>
                    <button
                      type="button"
                      disabled={
                        filteredRecords.at(-1)?.warning_id ===
                        selectedRecord.warning_id
                      }
                      onClick={() => moveSelection(1)}
                    >
                      Next warning
                    </button>
                  </div>
                  <label>
                    Review disposition
                    <select
                      value={selectedDecision.disposition}
                      onChange={(event) =>
                        updateDecision(selectedRecord.warning_id, {
                          disposition: event.currentTarget
                            .value as WarningReviewDisposition,
                        })
                      }
                    >
                      <option value="unreviewed">Unreviewed</option>
                      {DISPOSITIONS.map((value) => (
                        <option key={value} value={value}>
                          {value}
                        </option>
                      ))}
                    </select>
                  </label>
                  <label>
                    Private review note
                    <textarea
                      maxLength={2000}
                      rows={4}
                      value={selectedDecision.note}
                      onChange={(event) =>
                        updateDecision(selectedRecord.warning_id, {
                          note: event.currentTarget.value,
                        })
                      }
                    />
                  </label>
                </>
              )}
            </section>
          </div>
          <section aria-labelledby="pdf-review-heading">
            <h3 id="pdf-review-heading">Exact PDF page</h3>
            {pdfUrl === null ? (
              <p>Select and verify the exact PDF to render the chosen page.</p>
            ) : selectedRecord === null ? (
              <p>Select a warning to render its page.</p>
            ) : (
              <iframe
                className="pdf-review-frame"
                key={`${selectedRecord.warning_id}-${pdfUrl}`}
                src={`${pdfUrl}#page=${selectedRecord.page_index + 1}&zoom=page-width`}
                title={`Exact PDF page ${selectedRecord.page_index + 1}`}
              />
            )}
          </section>
          <section aria-labelledby="review-export-heading">
            <h3 id="review-export-heading">Export review proposal</h3>
            <label>
              Reviewer identifier
              <input
                value={reviewerId}
                onChange={(event) => {
                  setReviewerId(event.currentTarget.value);
                  setExportError(null);
                }}
              />
            </label>
            <button type="button" onClick={exportProposal}>
              Export reviewed dispositions
            </button>
            {exportError === null ? null : <p role="alert">{exportError}</p>}
          </section>
        </>
      )}
    </section>
  );
}

function displayCode(code: ExtractionWarningCode): string {
  return code === "pdf.low_text_density"
    ? "Low text density"
    : "Invalid block geometry";
}

function message(reason: unknown, fallback: string): string {
  return reason instanceof Error ? reason.message : fallback;
}

function downloadProposal(proposal: ExtractionWarningReviewProposal) {
  const blob = new Blob([`${JSON.stringify(proposal, null, 2)}\n`], {
    type: "application/json",
  });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = "extraction-warning-review-proposal.json";
  link.click();
  URL.revokeObjectURL(url);
}
