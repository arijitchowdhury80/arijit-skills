---
name: report-designer
description: "Use when producing audit reports, leave-behinds, or narrative deliverables that require magazine-style editorial layout with serif typography and structured reading flow. Do NOT confuse with theme-clean, theme-dashboard, theme-enterprise, or theme-professional — those are internal-only subskills invoked by frontend-builder, not directly invocable."
user-invocable: true
---

# Editorial Aesthetic: Design Language Specification

This is an aesthetic skin, not a validation gate. It defines HOW components should look and feel when building editorial/narrative content. Load alongside `frontend-design:frontend-design`.

## When to Use
- Audit reports and assessment deliverables
- Leave-behinds for executive audiences
- Content-heavy pages with narrative flow
- Any interface where reading experience and credibility are primary concerns

## Style Foundations
- **Visual style**: Modern editorial. Magazine-inspired. Clean, refined, content-focused. The content IS the design.
- **Typography**: Gelasio (primary serif, body + display), Ubuntu Mono (code/data). Scale: 14/16/18/24/32/40. Weights: 400 (body), 600 (subheads), 700 (headlines). Line height: 1.6 for body text.
- **Color tokens**: primary=#111111 (near-black), secondary=#f1f1f1 (light gray), success=#16A34A, warning=#D97706, danger=#DC2626, surface=#FFFFFF, text=#111827
- **Spacing**: 8pt baseline grid. Generous margins. Wide content column (max 720px for text). Pull quotes and figures can break the column.
- **Light theme**: White surface, near-black text. Maximum readability.

## Component Styling Rules

**Headlines**: Large, bold serif. Can use display size (32-40px). Short, punchy. Never more than 2 lines.

**Body Text**: Serif at 16-18px. Line height 1.6-1.7. Max line length ~65 characters. Paragraphs separated by spacing, not indentation.

**Pull Quotes / Callouts**: Break the column grid. Larger text, different weight or style. Used to highlight key findings or executive quotes.

**Data/Metrics**: Displayed as "magazine infographic" style -- large numbers with contextual labels. Inline with the narrative, not in separate dashboard widgets.

**Tables**: Minimal chrome. Thin horizontal rules only (no vertical borders). Zebra striping optional. Clean, typographic feel.

**Images/Screenshots**: Full-width or column-width. Subtle border or shadow. Always captioned. Captions in smaller sans-serif for contrast.

**Section Breaks**: Use whitespace and horizontal rules. No heavy dividers. The rhythm of the page should breathe.

**Cards (if needed)**: Minimal -- thin border, no shadow, no background fill. Content-first, not container-first.

## Anti-Generic-AI Checklist
- [ ] Serif typography (Gelasio), not sans-serif
- [ ] Reads like a magazine or McKinsey report, not a dashboard
- [ ] Data presented as narrative infographics, not generic charts
- [ ] Generous whitespace and clear content hierarchy
- [ ] Would a C-suite executive find this credible and professional?

## Accessibility
WCAG 2.2 AA. Keyboard navigation. Focus states visible. Semantic headings (h1-h6 in order). Screen-reader tested. Reduced-motion support. 44px+ touch targets.

---

### Attribution
Adapted from bergside/awesome-design-skills editorial aesthetic (typeui.sh, MIT license).
