# Instagram and local reference library

Catalog a specific Reel or post with `library add --catalog DIR --url URL`. This does a local write and preserves the canonical URL. Use `--download` for individual sources you can acquire, or `--folder PATH` to index an owned export or local collection. The catalog records when a reference has no local video. Media downloads use a public extractor and can fail because of platform access. Keep those entries so they can be matched to a supplied file later.

Use `study prepare --instagram URL --media FILE --out STUDY` for local footage from a Reel, then run the same deep-study workflow. Call `library sync --catalog DIR --entry ENTRY_ID --study STUDY` to index reviewed findings and link the preview frames. Search with `library search --catalog DIR QUERY`.

Use `library asset --catalog DIR --entry ENTRY_ID --file FILE --rights RIGHTS --source ORIGIN` to record a distinct file with the reuse terms you established. The catalog stores the original file identity, path and provenance. Captured preview frames are source evidence. List externally mentioned music, templates or presets as references unless you have separately acquired an authorized copy. Describe how a pattern looks and moves, and use named, observed, or inferred confidence for different kinds of evidence.
