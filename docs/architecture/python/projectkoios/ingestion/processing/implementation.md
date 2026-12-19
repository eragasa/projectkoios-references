<!-- Generated from specs/json/architecture/python/projectkoios/ingestion/processing/implementation.json. -->

# Local PDF processing jobs — implementation

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/python/projectkoios/ingestion/processing/implementation.json`](../../../../../../specs/json/architecture/python/projectkoios/ingestion/processing/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/python/projectkoios/ingestion/processing/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.ingestion.processing.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `eb4462bbb59f094bc05508068872e17235c0c9181e27fa2aadc7195122756144`

## Workspace and status

- `PdfProcessingWorkflow` uses existing Ingestion extraction, layout, and equation implementations. `LocalProcessingStatusStore` is configured with an existing private local directory. The caller must control this directory; it is not writable by an untrusted browser or external process.
- The PDF SHA-256 and processing profile jointly identify a job. The local store takes a nonblocking lock per job and publishes a bounded status snapshot by atomic replacement. Counts advance only after the corresponding files have been saved.
- Reading status never starts work. The snapshot reports the last saved stage, time, and checked counts, not worker liveness or file admission. Reusing a completed run rechecks the supplied PDF identity; it does not revalidate saved artifacts for reading.
- A failed or interrupted job preserves earlier outputs. There is no automatic retry, restart, or deletion. Any partial files from the current stage are not reported as a completed stage, and no PDF copy is written into the job directory.

## Related views

- [Overview](index.md)
- [Stage and artifact flow](schematics.md)
