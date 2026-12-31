# Local References console

## Try the isolated reading workspace

This example uses invented evidence only. It needs no catalog, PDF, jobs
folder or provider. From the workspace root, build and run the example:

```bash
uv sync --locked --all-packages --all-extras --group reference-console
npm --prefix typescript ci
npm --prefix typescript --workspace @projectkoios/reference-console run build
.venv/bin/python -B python/apps/reference-console/tests/reading_fixture.py
```

Append `/reading` to the printed `http://127.0.0.1:PORT` address. Choose
**Open transcript** to see the incomplete transcript, its Source ID,
Transcript ID and limitations. This does not open a PDF. Page headings and
span numbers help you navigate; they do not verify the text or its structure.

The transcript and draft appear side by side on wide screens and stack on
narrow screens. Choose **Write draft** to jump to the text box. **Return to
source** takes you back to the transcript heading. **Focus on source** hides
the draft without clearing it. Use **Return to draft** to resume editing.

Select 1–256 spans in any order; the preview uses source order. Enter a
printed section (for example `2.9`), pages read, coverage of the selected
spans, title and synthetic draft text. Pages and coverage are your entries,
not measurements. **Preview note** reopens the configured evidence and
compares it with the displayed opening. The preview formats scope and
coverage labels above your draft. The proposed basename is not a saved file.

### Read with the keyboard

- From the transcript heading, press **Tab** for the first span, or
  **Shift+Tab** for the draft shortcut. Press **Shift+Tab** once more to
  reach **Focus on source**, then **Enter** to activate it.
- In source focus mode, tab to **Read transcript** and press **Enter**.
  Use **Page Down** and **Page Up** to read. Press **Shift+Tab** to return
  to **Read transcript** before pressing **Escape** to leave focus mode.
  Escape inside the transcript does not reach the workspace. To resume
  writing directly, use **Shift+Tab** again from **Read transcript** to
  reach the draft shortcut when available, then press **Enter**.
- After a successful preview, tab to **Read preview** and press **Enter**.
  Use the same page keys. **Shift+Tab** returns to **Read preview**;
  another **Shift+Tab** reaches **Back to draft**.

Edits remove the old preview. If a draft is invalid or too large, correct it
and choose **Preview note** again. If you moved back to the source while
waiting, the workspace leaves you there. Return to the draft to see the
message beside **Preview note**.

**Close and clear draft** or loss of the opening discards the draft.
Do not enter private material. Stop the server with Ctrl+C.

The regular processing console below does not enable reading access.

## Ingestion activity

The console lists references with an exact PDF binding in one configured
collection. Choose a reference to see the last saved processing stage. The
browser and server only read status; closing either one does not stop a job.

## Set up an isolated local instance

Use an existing References SQLite catalog, its supported SHA-256 PDF store
(`<sha256>.pdf` objects), and a separate, private directory for saved work.
This does not initialize a catalog, import a bibliography, create bindings or
migrate a historical store. Do not point the console at the historical
`blobs/sha256/…` store. Run these commands from the workspace root:

```bash
uv sync --locked --all-packages --all-extras --group reference-console
npm --prefix typescript ci
npm --prefix typescript run build
```

Replace these example variables with explicitly approved local paths and the
exact collection ID. Create a new jobs directory only if one has not already
been configured. Keep it outside the checkout; it contains extracted source text.

```bash
CATALOG=/absolute/private/catalog/catalog.sqlite3
OBJECTS=/absolute/private/objects
JOBS=/absolute/private/processing
COLLECTION=your-collection-id
mkdir -m 700 "$JOBS"
```

## Receive and process a staged PDF

Use the expected SHA-256 and byte count from the acquisition record, not a
hash computed from an unidentified file. This command reads one local file,
verifies it, and stores it using the same References receipt operation. It
starts processing immediately after receipt, in the same command. There is no
second confirmation, URL fetch, browser upload, or citation binding. The
console reads PDFs up to 50,000,000 bytes; it rejects larger files without
truncating them. This does not change the separate streamed receipt limit.

```bash
.venv/bin/python python/apps/reference-console/console.py \
  --catalog "$CATALOG" --objects "$OBJECTS" --jobs "$JOBS" \
  acquire --source "$STAGED_PDF" --sha256 "$EXPECTED_SHA256" \
  --byte-count "$EXPECTED_BYTE_COUNT"
```

Optional `--source-link` records where you obtained the PDF without accessing
that link. The command reports the receipt ID before processing and reports
the saved job status on completion. A bad hash or byte count will not publish
the PDF. A processing failure does not undo a successful receipt. If execution
stops between receipt and the first saved status, rerun the same command to
reuse the stored PDF and make the handoff. Neither the website nor the HTTP
server has to run. The site can show the job only after the exact PDF has been
separately bound to a reference in the selected collection.

## Process a bound PDF

Run this in a separate terminal using the full recorded binding ID, not a
citation key or filename. No site or HTTP server needs to be running.

```bash
.venv/bin/python python/apps/reference-console/console.py \
  --catalog "$CATALOG" --objects "$OBJECTS" --jobs "$JOBS" \
  --collection "$COLLECTION" process --binding-id "$BINDING_ID"
```

The worker verifies the stored PDF and saves native extraction (including plain
page text), deterministic page layout, and equation candidates in that order.
It reads the existing PDF without copying it. The returned job ID names the
output directory under `$JOBS`; `raw/`, `layout/`, and `equations/` are saved
there as the stages finish. A later failure does not remove earlier output.
A repeated completed run checks the source bytes and returns the same saved
status. If a worker is interrupted, the snapshot is only the last known stage,
not a liveness check. Failed and interrupted runs are preserved, not resumed or
silently overwritten in this first version.

## Observe a job

```bash
.venv/bin/python python/apps/reference-console/console.py \
  --catalog "$CATALOG" --objects "$OBJECTS" --jobs "$JOBS" \
  --collection "$COLLECTION" serve \
  --web-dist typescript/apps/reference-console/dist/web
```

Open <http://127.0.0.1:51356/>. Select a bound reference under **Ingestion
activity**. An unopened job shows **No saved processing run**. When a job
publishes a stage, the page receives the latest saved status. Reloading shows
the latest status rather than replaying all changes. Use Ctrl-C in the server
terminal to stop serving the site, not the independent processing terminal.

An ambiguous page was analyzed but does not have a reliable automatic reading
order. A complete job here means that deterministic extraction, layout and
equation detection finished. It does not produce a clean transcript or a
review decision. The console does not serve PDFs.

## Open saved native text

The console shows counts only by default. To permit local viewing for an exact
binding in the served collection, append `--page-view-binding "$BINDING_ID"`
to the `serve` command. Repeat the flag for each separately approved binding.

Under **Ingestion activity**, choose the reference, enter the one-based physical
PDF page (not its printed label), and select **Open saved page**. The viewer
shows saved native text and any published automatic layout warnings. It does
not rerun processing. Published text remains available even if a later stage
fails.

When Pi is configured, select text in **Exact saved text** and use **Use
selection in Pi draft**. This copies the selection, binding, and revision but
sends nothing. Review the draft and grant fresh permission before submitting
private text. The page-view flag does not configure Pi or authorize a provider.
