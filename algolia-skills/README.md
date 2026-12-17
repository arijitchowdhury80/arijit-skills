# Algolia skills (archived)

Archived from Arijit's time at Algolia; kept for history; not installed.

`install.sh` only walks `skills/`, so nothing in this folder is linked into
`~/.claude/skills`, `~/.agents/skills` or `~/.codex/skills`.

| Folder | What it held |
|---|---|
| `algolia-audit-skills/` | The Algolia Search Audit pipeline and its intelligence modules |
| `algolia-branding-skills/` | Brand content generator (`algolia-branding`), compliance gate (`algolia-brand-check`) and shared brand reference (`algolia-core-assets`) |
| `algolia-data-enrichment/` | Grounded index enrichment (CLI and Python package) |
| `algolia-workspace-skills/` | Google Workspace, scheduling, writing, presentation, content-fetch and competitive-research skills |

## Known limits

- The workspace skills came from the Algolia-Workspace-Plugin and read files from that
  plugin's root (`config/voice-profile.*.json`, `CLAUDE.md`, `SECURITY.md`). Those are
  not part of this archive, so 3 of the 29 `algolia-workspace-email` tests fail here.

## What was changed when archiving

- Personal and colleague details were replaced with placeholders
  (`owner@company.example`, `pat@company.example`, and similar).
- Private hosts are read from the environment (`SCOUT_HOSTED_BASE_URL`,
  `ALGOLIA_DESIGN_SYSTEM_PATH`) instead of being written in the files.
- Algolia's own brand binaries (logos, photography, icons, slide templates)
  were removed. The methods and text that refer to them are kept. Removed files:

  - `algolia-branding-skills/algolia-core-assets/brand-core/assets/photography/photography-02.png`
  - `algolia-branding-skills/algolia-core-assets/brand-core/assets/photography/photography-03.png`
  - `algolia-branding-skills/algolia-core-assets/brand-core/assets/photography/photography-01.png`
  - `algolia-branding-skills/algolia-core-assets/brand-core/assets/photography/photography-00.png`
  - `algolia-branding-skills/algolia-core-assets/brand-core/assets/photography/photography-04.png`
  - `algolia-branding-skills/algolia-core-assets/brand-core/assets/photography/photography-05.png`
  - `algolia-branding-skills/algolia-core-assets/brand-core/assets/photography/photography-07.png`
  - `algolia-branding-skills/algolia-core-assets/brand-core/assets/photography/photography-06.png`
  - `algolia-branding-skills/algolia-core-assets/brand-core/assets/photography/3YR6kDiDDDptJG5iWvAA.png`
  - `algolia-branding-skills/algolia-core-assets/brand-core/assets/photography/ckK3LpCAURLTsjonooqS.png`
  - `algolia-branding-skills/algolia-core-assets/brand-core/assets/logo/Algolia-mark-square-blue.png`
  - `algolia-branding-skills/algolia-core-assets/brand-core/assets/logo/Algolia-mark-circle-blue.svg`
  - `algolia-branding-skills/algolia-core-assets/brand-core/assets/logo/Algolia-mark-white.png`
  - `algolia-branding-skills/algolia-core-assets/brand-core/assets/logo/Algolia-logo-blue.png`
  - `algolia-branding-skills/algolia-core-assets/brand-core/assets/logo/Algolia-logo-blue.svg`
  - `algolia-branding-skills/algolia-core-assets/brand-core/assets/logo/Algolia-mark-white.svg`
  - `algolia-branding-skills/algolia-core-assets/brand-core/assets/logo/Algolia-mark-circle-blue.png`
  - `algolia-branding-skills/algolia-core-assets/brand-core/assets/logo/Algolia-mark-square-blue.svg`
  - `algolia-branding-skills/algolia-core-assets/brand-core/assets/logo/Algolia-mark-circle-white.png`
  - `algolia-branding-skills/algolia-core-assets/brand-core/assets/logo/Algolia-mark-blue.png`
  - `algolia-branding-skills/algolia-core-assets/brand-core/assets/logo/Algolia-mark-rounded-white.png`
  - `algolia-branding-skills/algolia-core-assets/brand-core/assets/logo/Algolia-logo-white.png`
  - `algolia-branding-skills/algolia-core-assets/brand-core/assets/logo/Algolia-mark-rounded-blue.png`
  - `algolia-branding-skills/algolia-core-assets/brand-core/assets/logo/Algolia-mark-square-white.png`
  - `algolia-branding-skills/algolia-core-assets/brand-core/assets/logo/Algolia-mark-rounded-blue.svg`
  - `algolia-branding-skills/algolia-core-assets/brand-core/assets/logo/Algolia-mark-square-white.svg`
  - `algolia-branding-skills/algolia-core-assets/brand-core/assets/logo/Algolia-logo-white.svg`
  - `algolia-branding-skills/algolia-core-assets/brand-core/assets/logo/Algolia-mark-rounded-white.svg`
  - `algolia-branding-skills/algolia-core-assets/brand-core/assets/logo/Algolia-mark-blue.svg`
  - `algolia-branding-skills/algolia-core-assets/brand-core/assets/logo/Algolia-Logo-Pack-2022.zip`
  - `algolia-branding-skills/algolia-core-assets/brand-core/assets/logo/Algolia-mark-circle-white.svg`
  - `algolia-branding-skills/algolia-core-assets/brand-core/assets/icons/icon-yzDo5osXW59FqYgZT6HH.svg`
  - `algolia-branding-skills/algolia-core-assets/brand-core/assets/icons/3YR6kDiDDDptJG5iWvAA.png`
  - `algolia-branding-skills/algolia-core-assets/brand-core/assets/icons/ckK3LpCAURLTsjonooqS.png`
  - `algolia-branding-skills/algolia-core-assets/brand-core/assets/slide-template/3YR6kDiDDDptJG5iWvAA.png`
  - `algolia-branding-skills/algolia-core-assets/brand-core/assets/slide-template/ckK3LpCAURLTsjonooqS.png`
  - `algolia-branding-skills/algolia-shared-reference/brand-core/assets/icons/*` and `.../slide-template/*` (5 files, from the older `algolia-shared-reference`)
  - `algolia-audit-skills/algolia-search-audit/Algolia-mark-blue.png`
