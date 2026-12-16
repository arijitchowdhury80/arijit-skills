---
name: homes-agent-collection
description: Collect, audit, or refresh a ZIP-based Homes.com real-estate agent dataset using browser automation, preserving raw evidence, deduplicating profiles, and reporting coverage. Use for Homes agent-directory and agent-profile collection; not for certifying current property listings.
---

# Homes agent collection

Use this skill for agent discovery and profile enrichment, or to analyze an existing Homes agent collection. The browser-first pilot procedure and its limits are in [references/pilot-procedure.md](references/pilot-procedure.md); read it before live collection or adapting the collector. Do not treat the pilot's ZIP, selectors, counts, or local collector as a production API.

## Before acquiring data

1. Establish the requested ZIP(s), agent scope, output destination, and whether this is a one-time validation or recurring collection. Carry out the collection only when the user has requested it; do not treat a planning request as authorization to fetch data.
2. Inspect existing raw runs and database coverage first. Avoid repeating a paid run or re-opening pages already captured merely to learn a field that is present in saved evidence.
3. Show the planned browser views, approximate page/profile count, fields, output, stop conditions, and any cost before launching a material collection. Do not start an Apify actor as an implicit fallback. An actor requires its current schema, expected fields, pricing, exact input, and explicit user approval.

## Browser-first collection

- Discover agents from the ZIP directory using actual site controls and pagination. Multiple sorts or filters may expose different subsets under a per-view page cap. Keep each search view as a separate observation; compare their exact agent-ID sets before computing a union. Site-reported total, reachable cards, and deduplicated agents are three different measures.
- Save raw directory-card evidence and provenance: source URL, ZIP, sort/filter view, page, position, capture time, visible fields, extraction status, and raw HTML/text when permitted. Deduplicate identities by stable profile ID or exact canonical profile URL, never by name alone. Preserve repeated observations and historical-only IDs.
- Enrich profiles by opening the saved exact profile URL and checking identity. Capture structured contact, brokerage (including office address when shown), experience, website/social links, biography, home types, license, historical sales metrics, education, awards/designations, FAQ, and any candidate listing links present. Save the raw text/HTML for those sections even when a structured parser is unavailable. Distinguish `not shown`, `not parsed`, `blocked`, and `not checked`; a blank field is not zero. An `h1` alone does not establish that the rest of a profile loaded.
- Treat phone type, website ownership, agent-reported experience, and profile metrics according to their actual evidence. Do not relabel historical sales as current inventory. A profile's “active listings” section provides candidate agent–property edges, not verified active status.
- Use bounded pacing and checkpoint/resume. On a block, CAPTCHA, unexpected identity, repeated page failure, or major selector drift, stop and report rather than bypassing controls or silently accepting partial output.

## Storage and QA contract

Keep source observations separate from canonical agents. For each run, retain run parameters, collection time, source, counts, errors, and raw evidence. Use append-only profile snapshots; maintain derived latest views separately. Exact agent IDs are the deduplication key. Future refreshes must not overwrite the prior evidence needed to explain field changes or disappearances.

Before reporting completion, check page labels and counts, duplicate IDs within each view, cross-view overlap, profile URL/ID match, loaded/error rates, field presence, and database integrity. Compare each field's presence and normalized values with any earlier snapshot; distinguish site changes from extraction loss, and do not call two runs identical merely because names/IDs match. Check that expected profile sections actually loaded and flag sparse profiles for review. Report the claimed site total separately from reachable and collected counts. A successful browser load or saved batch is not proof of complete ZIP coverage.

Hand listing candidates to a separate listing-collection/verification workflow that can also discover the ZIP's listing population independently. That workflow must reconcile property IDs, agent roles, ZIP, sale/rent status, and dated status evidence. Do not certify, mark sold, or delete a listing solely because it appears or disappears on an agent profile.

For recurring agent refreshes, capture a dated snapshot and compare content hashes/fields before updating derived records. Make cadence configurable from measured change rates; do not hardcode the pilot's ZIP or a universal schedule. An unattended collector requires a separately validated worker and scheduler—the interactive browser procedure alone is not one.
