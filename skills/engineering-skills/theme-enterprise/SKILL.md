---
name: theme-enterprise
description: "Internal sub-skill loaded by frontend-builder at aesthetic selection (Step 7). Do not invoke directly — invoke frontend-builder instead."
user-invocable: true
---

# Enterprise Aesthetic: Design Language Specification

This is an aesthetic skin, not a validation gate. It defines HOW components should look and feel when building enterprise-facing interfaces. Load alongside `frontend-design:frontend-design`.

## When to Use
- Enterprise-facing UIs and AE/BDR tools
- CRM-like views and workflow management
- Data-driven business applications
- Tools where trust and clarity are primary concerns

## Style Foundations
- **Visual style**: Clean, high-contrast, enterprise. Structured layouts with comfortable density. Professional and trustworthy.
- **Typography**: Ubuntu (primary), Oswald (display/headings), Ubuntu Mono (code). Desktop-first expressive scale. Weights: 400 (body), 500 (labels), 700 (headings).
- **Color tokens**: primary=#072C2C (deep teal), secondary=#FF5F03 (accent orange), success=#16A34A, warning=#D97706, danger=#DC2626, surface=#EDEADE (warm cream), text=#111827
- **Spacing**: Comfortable density mode. Generous padding in cards and forms. Clear separation between sections.
- **Light theme by default**: Warm cream surface, dark text, high contrast

## Component Styling Rules

**Cards**: Clean borders, no glass effects. Subtle shadow for elevation. Structured internal layout with clear sections. Header/body/footer pattern.

**Tables**: Full-featured data tables with sort, filter, pagination. High row density option. Strong header row with primary background. Clear cell borders.

**Forms**: Generous spacing between fields. Clear labels above inputs. Validation messages inline. Multi-step forms with progress stepper.

**Navigation**: Top bar + sidebar hybrid. Breadcrumbs for deep navigation. Tab-based section switching within pages.

**Buttons**: Primary = deep teal fill. Secondary = outlined. Accent (CTA) = orange fill. Clear hierarchy between primary/secondary/tertiary actions.

**Data Visualization**: Light backgrounds, bold data lines. Grid lines visible. Axis labels always present. Tooltips with structured data display.

## Anti-Generic-AI Checklist
- [ ] Uses Ubuntu/Oswald fonts, not default system fonts
- [ ] Warm cream surface, not cold white or gray
- [ ] Orange accent used sparingly for CTAs, not everywhere
- [ ] Layout feels "enterprise tool" not "AI-generated landing page"
- [ ] Comfortable density -- not cramped, not wasteful

## Accessibility
WCAG 2.2 AA. Keyboard-first. Visible focus states. High-contrast text on cream surface.

---

### Attribution
Adapted from bergside/awesome-design-skills enterprise aesthetic (typeui.sh, MIT license).
