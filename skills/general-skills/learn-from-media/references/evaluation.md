# Evaluation contract

Record native pipeline behavior and any manually repaired behavior separately.

Mechanical checks: dependency availability; media decodes; full/partial transcription scope; input/output record counts; missing/duplicate IDs; timestamp order and bounds; all segment artifacts exist; exact frame/clip range; stage errors and exit status. Record model, language, runtime and actual cost when observable. Unknown is not zero.

Knowledge checks: read/extracted segment coverage; use-case coverage; source fidelity; claim-to-evidence linkage; visual gaps; corrections; usefulness and readability. Score these 0 to 5 with explicit reasons. Do not present a record-preservation percentage as semantic accuracy. Reviewer identity matters: same-agent review is not independent. Leave the user's rating pending until supplied.

Hard failures: silent speech loss, fabricated evidence, full-source claims from partial ASR, omitted failed stages, screenshots described without inspection, demo claims presented as independent tests.

Run `python3 <skill>/scripts/test_video.py` after changing mechanics. Its fixtures test continuation preservation, timestamp formats, untimed text, bad timestamps and offsets, actual media windows, and run failure states. Then run a real recording pilot; fixture success does not establish ASR quality or all-media robustness.

Keep an append-only run history in the user's project, with skill/script hashes, scores, error logs and user feedback. Compare skill revisions on the same corpus and a held-out source before declaring improvement.
