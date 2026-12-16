---
name: ui-architect
description: "Use when designing the frontend architecture for a LENS page — producing component hierarchy, routing, state management, design tokens, and ASCII wireframes as a vaulted architecture document. Do NOT use when the goal is to build and ship UI code — use frontend-builder instead."
---

# UI Architecture Design (LENS)

Design frontend page architecture with component hierarchy, routing, state management, design tokens, and ASCII wireframes -- customized for the LENS platform.

## Input

Accept page or feature name as `$ARGUMENTS`.

### Context Sources (read in order)

1. **Project AGENTS.md** at the repo root for active context, session protocol, and stack details.
2. **Obsidian vault spec** for the page: `~/Dropbox/AI-Development/Obsidian/Arijit-Second-Brain/Projects/LENS/Specs/` -- find the spec that matches the page name.
3. **Design system**: `~/Dropbox/AI-Development/Obsidian/Arijit-Second-Brain/Projects/LENS/Design/` -- read existing UI architecture docs and design tokens.
4. **Voice and format** (Editorial screens only): read `~/Dropbox/AI-Development/Obsidian/Arijit-Second-Brain/Voice/LENS.md` and `~/Dropbox/AI-Development/Obsidian/Arijit-Second-Brain/Format/Newsletter.md`.
5. **Architecture manifesto**: `~/Dropbox/AI-Development/Obsidian/Arijit-Second-Brain/Architecture/Manifesto.md` for module contracts and data contracts.
6. **Existing codebase patterns**: scan `apps/web/`, `packages/ui/`, `packages/types/`, and `packages/mock-data/` for established component patterns and type definitions.

## LENS Two-Mode Architecture

Every page belongs to one of two modes. The architecture document MUST declare which mode the page belongs to and specify how it bridges to the other mode.

### READ Mode (Editorial)

The Weekly Issue -- a curated, opinionated narrative about what happened this week. Fixed 9-section structure:

| # | Section | Purpose |
|---|---------|---------|
| 1 | Cover | Hero visual, issue metadata, one-line thesis |
| 2 | Opener | Two-paragraph contextual hook |
| 3 | Thesis | The week's central argument with evidence |
| 4 | What Performed | Top content ranked by engagement with provenance |
| 5 | Cohort Comparison | Performance vs. peer set |
| 6 | Named Engagers | High-value individuals who engaged |
| 7 | Network Movements | Follower/connection changes |
| 8 | Content Briefs | Actionable recommendations for next week |
| 9 | Colophon | Methodology, data freshness, source list |

**Voice rules** (from Voice/LENS.md): third-person observer, no em-dashes, no exclamation points, no hedge words. Every claim backed by a source.

**Format rules** (from Format/Newsletter.md): section connectors between each section, provenance badges on every data point, methodology footnotes.

### EXPLORE Mode (Workbench)

Investigation surface with three axes:

- **TIME**: date range selector (week, month, quarter, custom)
- **ENTITY**: company, competitor, cohort, individual
- **LENS**: the analytical perspective applied to the data

Available lenses (current and planned):

| Lens | Status | Purpose |
|------|--------|---------|
| Content Gap | Active | What topics competitors cover that you do not |
| Narrative Gap | Active | What narratives competitors own that you do not |
| Cohort Gap | Planned | How your metrics compare to your peer cohort |
| Switcher Signal | Planned | Who is engaging with competitors but not you |

### Bridge Patterns

- **READ to EXPLORE**: Every claim in Editorial sections renders a right-arrow icon. Clicking it opens Explore pre-filtered to the relevant TIME, ENTITY, and LENS for that claim.
- **EXPLORE to READ**: The Workbench has a "Pin to next issue" action that bookmarks a finding for inclusion in the next Weekly Issue draft.

## Process

1. **Requirements Review**:
   - Read the relevant spec from the Obsidian vault (`Projects/LENS/Specs/`)
   - Read the design system docs from the vault (`Projects/LENS/Design/`)
   - Identify user flows and interaction patterns
   - List all data the page needs to display and all actions users can take
   - Declare: is this a READ mode page, EXPLORE mode page, or bridge component?
   - Note any real-time or streaming data requirements

2. **Information Architecture**:
   - Organize page content into a hierarchy (primary, secondary, tertiary)
   - Define content zones and their relative priority
   - Map user attention flow (F-pattern, Z-pattern, or custom)
   - Identify progressive disclosure opportunities
   - For Editorial sections: follow the section order and connector pattern from Format/Newsletter.md
   - For Workbench pages: define the TIME x ENTITY x LENS filter bar layout

3. **Component Decomposition**:
   - Break the page into a component tree with clear parent-child relationships
   - For each component: name, props interface (TypeScript), children, responsibilities
   - Identify shared components from `@lens/ui` (packages/ui) vs page-specific components
   - Map to existing shadcn/ui primitives where applicable
   - Shared types come from `@lens/types` (packages/types)
   - Mock data comes from `@lens/mock-data` (packages/mock-data)
   - For Editorial: include ProvenanceBadge, SectionConnector, MethodologyFootnote, and ExploreArrow (READ-to-EXPLORE bridge) components
   - For Workbench: include FilterBar (TIME x ENTITY x LENS), PinToIssue (EXPLORE-to-READ bridge) components

4. **Routing Design**:
   - Define URL patterns following Next.js 16 App Router conventions
   - Editorial: `/issue/[issueId]`, `/issue/[issueId]/[sectionSlug]`
   - Workbench: `/explore?time=...&entity=...&lens=...`
   - Specify route guards (auth, permissions, feature flags)
   - Plan lazy loading boundaries for code splitting
   - Define query parameter handling and deep linking support
   - Bridge links: define the URL transformation from READ claim to EXPLORE pre-filtered URL

5. **State Management Strategy**:
   - Classify state: local component state, shared page state, global app state, server state
   - Define TanStack Query (React Query) cache keys and invalidation strategy for server state
   - Use `@tanstack/react-query` -- query keys follow `[domain, entity, params]` convention
   - Specify optimistic updates and error rollback patterns
   - Document state machines for complex interaction flows
   - For Workbench: filter state (TIME x ENTITY x LENS) lives in URL search params, synced via `useSearchParams`

6. **Design Token Mapping**:
   - Map Tailwind utility classes to semantic design tokens
   - Specify color, spacing, typography, and shadow tokens per component
   - Define responsive breakpoints and layout shifts
   - Document animation and transition specifications
   - Reference existing tokens from `@lens/ui` before defining new ones

7. **Wireframing**:
   - Create ASCII wireframes for desktop and mobile layouts
   - Annotate interactive elements and state changes
   - Show loading, empty, and error states
   - For Editorial: show section connectors, provenance badges, and explore arrows
   - For Workbench: show the filter bar, results area, and pin-to-issue actions

## Output Sections

1. **Page Overview** -- Purpose, mode (READ/EXPLORE/bridge), primary user flow, key interactions, success metrics. Declare how this page connects to the other mode.

2. **Information Architecture** -- Content hierarchy with priority levels and attention flow pattern. For Editorial: section position within the 9-section Issue. For Workbench: filter axis configuration.

3. **Component Tree** -- Hierarchical tree with component names, props interfaces (TypeScript), responsibilities, and shadcn/ui mappings. Distinguish `@lens/ui` shared components from page-specific components.

4. **ASCII Wireframe** -- Desktop and mobile wireframes with annotated interactive elements, loading states, empty states, and error states. Show bridge elements (explore arrows or pin-to-issue).

5. **Routing Structure** -- Next.js 16 App Router URL patterns, route guards, lazy loading boundaries, query parameter handling. Include bridge link URL transformations.

6. **State Management** -- State classification table, TanStack Query cache strategy (query keys, stale times, invalidation), optimistic update patterns, state machine diagrams for complex flows.

7. **Design Tokens** -- Color, spacing, typography, and shadow tokens per component; Tailwind class mappings. Reference `@lens/ui` token layer.

8. **Responsive Strategy** -- Breakpoints (sm/md/lg/xl), layout shifts per breakpoint, touch target sizing for mobile.

9. **Accessibility Requirements** -- WCAG 2.1 AA compliance checklist: keyboard navigation, ARIA labels, focus management, screen reader flow, color contrast.

10. **API Data Requirements** -- TypeScript interfaces for all data the page consumes. Every interface MUST align with the backend ModuleOutput contract shape:

```typescript
interface ModuleOutput {
  trace_id: string;
  module_id: string;
  status: "ok" | "partial" | "error";
  findings: Finding[];
  sources: Source[];
  failures: Failure[];
}

interface Finding {
  id: string;
  claim: string;           // The human-readable assertion
  evidence: Evidence[];    // Supporting data points
  confidence: number;      // 0-1
  explore_link?: {         // READ->EXPLORE bridge params
    time: string;
    entity: string;
    lens: string;
  };
}

interface Source {
  source_url: string;
  captured_at: string;     // ISO 8601
  method: string;          // "api" | "scrape" | "manual" | "derived"
}

interface Evidence {
  metric: string;
  value: number | string;
  source_url: string;
  captured_at: string;     // ISO 8601
  method: string;
}
```

Every data shape that surfaces a number or claim MUST include `source_url`, `captured_at`, and `method` for provenance. No naked numbers. No unattributed claims.

Define TanStack Query hooks, cache keys, and mock data file paths in `@lens/mock-data`.

## Stack Reference

| Layer | Technology |
|-------|-----------|
| Framework | Next.js 16 (App Router) |
| Language | TypeScript strict |
| Styling | Tailwind CSS |
| Components | shadcn/ui |
| Package manager | pnpm |
| Monorepo | Turborepo |
| Server state | TanStack Query (React Query) |
| Shared components | `@lens/ui` (packages/ui) |
| Shared types | `@lens/types` (packages/types) |
| Mock data | `@lens/mock-data` (packages/mock-data) |
| Deploy | Vercel (root directory = apps/web) |

## Output Location

Write the completed architecture document to:

```
~/Dropbox/AI-Development/Obsidian/Arijit-Second-Brain/Projects/LENS/Design/UI-ARCH-<page-name>.md
```

Replace `<page-name>` with the kebab-case page name from `$ARGUMENTS` (e.g., `UI-ARCH-weekly-issue.md`, `UI-ARCH-content-gap-explorer.md`).

Path validation: the LENS vault Specs and Design directories named above are currently missing. Do not claim to have read them or substitute an old Google Drive location. Report the missing source before dependent work; do not fabricate specifications.
