# Observed agent-directory procedure and limits

This reference describes the September 29, 2026 ZIP `30030` pilot. It is evidence for designing future runs, not a promise that Homes.com will keep the same UI or permit recurring extraction. The project runbook is `docs/processes/homes-agent-browser-collection.md` in the Homes project mirror; consult it and the saved data when available.

## What was observed

- A historical Tahta ZIP-only directory run produced 624 agents from the default search view. The page header reported 2,117, while visible pagination ended at page 13, results 577–624. Three IDs from earlier filtered samples made 627 previously known agents. These actor runs are not required steps in the browser workflow.
- With connected interactive Chrome, Recommended and Current Listings (High to Low) were each paged through all 13 pages, with 48 cards per page. Each saved view had 624 unique profile IDs; overlap was 295, union was 953. Unioning that with the 627 prior IDs yielded 956 agents, including 329 new profiles and three historical-only IDs. These numbers are pilot observations, not fixed ceilings or completeness guarantees.
- The 329 new profile URLs all loaded in that pass. The browser supplied website links, experience, phone, home types, biography and other visible profile information beyond prior actor output. The pilot database had 956 agent identities and browser-profile records. Candidate property links from the 329 newly captured profile listing sections numbered 1,743 distinct URLs; their active status and ZIP membership were **not** verified. Earlier browser profiles did not save the same listing section.
- A second independent ZIP-30030 browser pass collected 624 cards in each of the same two views, with 951 distinct agent IDs. All 951 exact profile URLs were opened and saved in a separate `Agent2-table`. The fresh IDs overlapped 950 of the 956 agents in the earlier combined database; one was fresh-only and six earlier-only. This is high identity agreement, not an identical snapshot or proof of full site coverage. The second pass exposed a capture gap: office address, education, awards, and FAQ appeared in saved page text for many profiles but were not individually parsed into columns. Future runs should preserve those sections' raw evidence and check structured-field coverage before calling a profile complete.
- Hosted Scout `/scrape` was blocked by Akamai for one directory and one profile test. Scout `/structure` parsed supplied browser-captured HTML. Scout is a possible structuring component, not a proven Homes acquisition source. Do not assume proxy/stealth changes or public CDP exposure are acceptable solutions.

## Reusable capture method

1. Open the ZIP directory in the connected interactive browser. Check the displayed ZIP, header total, page label, and agent cards. Use the site's Sort and Next controls rather than guessing pagination URLs.
2. For each selected view, record the search URL, sort/filter settings, page number, result range, card count, and capture time. Read the agent profile links and visible card fields. The observed card container was `article.agent-placard-container`; verify selectors afresh against the current page.
3. Save each card observation with raw text/HTML and its position. Extract profile ID from the profile URL, compute per-view distinct IDs and cross-view overlap, and preserve both membership and card observations even for repeated agents.
4. Open new or due-for-refresh profiles by exact URL. Confirm URL and identity; capture full profile evidence plus extracted fields. Observed areas included `.adp-bio-container`, `.quick-info-container`, `a[aria-label="Link to Agent Website"]`, `.stats-container.desktop`, `.adp-contact-container`, and `#active-listings-carousel-container`; these are not stable contracts. In the independent validation pass, an `h1` could appear before biography/contact/listing sections. Check expected sections, make a bounded recheck for an unexpectedly sparse page, and record a genuinely sparse page rather than filling it from an older snapshot.
5. Save batches with acknowledgments and checkpoints. Verify database counts, profile capture statuses, unique URL/ID consistency, error records, and integrity before declaring success. Do not silently substitute the site's reported total for actual collection.

## Minimum data layers

| Layer | Identity and provenance | Purpose |
| --- | --- | --- |
| Collection run | Run ID, ZIP, views, start/end times, source, status | Explain scope and coverage |
| Directory observation | Run/view/page/position, raw card, capture time | Preserve what was displayed |
| Directory membership | Run/view/agent ID | Show how the agent was discovered |
| Agent identity | Stable Homes profile ID and canonical URL | Exact deduplication |
| Agent profile snapshot | Agent ID, capture time, URL, status, raw evidence, parsed fields | Track facts and changes without overwriting history |
| Agent–property candidate | Agent ID, property URL/ID, source snapshot | Listing handoff only; not active-status proof |

The local pilot's `agent_web_enrichment` stores only the latest browser record per agent. A recurring implementation must change that to append-only snapshots and build a separate latest view. The local `pilot/browser_agent_collector.py` also hardcodes ZIP-30030 dataset IDs and should not be reused unchanged for another ZIP.
