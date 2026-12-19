# PDF intake and ingestion

The bibliography entry, the stored PDF, and the files produced by extraction
are separate. A bibliography entry doesn’t mean we have the PDF. A file in
Downloads isn’t in the PDF store until intake checks it and saves it there.

## Run native extraction

1. Select the exact edition, such as a numbered preprint revision or the
   published version. Keep its source URL and verify that you downloaded the
   intended file.
2. If your installation has a References PDF store, use [PDF receipt](../../document-reference-operations.md#pdf-receipt)
   to save the file by SHA-256. The receipt records the hash, file size, and
   source link if supplied. Saving the PDF does not link it to a citation key
   or start extraction.
3. For a standalone local run, give `koios-ingest-pdf` the path to the selected
   PDF and where it came from. Write the output to a new folder outside Git.
   This command extracts text; it does not copy the PDF into a store.

   ```bash
   koios-ingest-pdf "$PDF_PATH" \
     --source-id "$SOURCE_ID" \
     --locator "$SOURCE_LOCATOR" \
     --output "$OUTPUT_DIR/raw-extraction.json" \
     --raw-text-directory "$OUTPUT_DIR/pages"
   ```

   See [PDF byte extraction](../../architecture/python/projectkoios/ingestion/pdf/artifacts/index.md)
   for the output files and extraction limits.

## Read the progress stages

| Stage | What it tells you |
| --- | --- |
| PDF verified and stored | The PDF store has the exact file. This does not link it to a citation key or grant redistribution rights. |
| Native extraction completed | The extractor saved raw text and the position of each block. It hasn’t checked the reading order or equations. |
| Layout proposed | The [layout processor](../../architecture/python/projectkoios/ingestion/layout/contracts/DeterministicLayoutProcessor/index.md) suggested how to group and order blocks on each page. It flags ambiguous pages. The result is not a reviewed transcript. |

For a [References console job](reference-console.md), the status reports the
last saved stage and checked page count, not a percentage or worker liveness.
If layout fails, the page text already saved by extraction remains available.
The console observes these stages but does not open saved page text or PDFs.

The standalone extraction command does not start layout. Finishing extraction
or layout does not review the paper, confirm that it supports a claim, add it to
Search, or publish it.
