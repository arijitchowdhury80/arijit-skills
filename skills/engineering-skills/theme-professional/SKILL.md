---
name: theme-professional
description: "Internal sub-skill loaded by frontend-builder at aesthetic selection (Step 7). Do not invoke directly — invoke frontend-builder instead."
user-invocable: true
---

# Professional Aesthetic: Design Language Specification

This is an aesthetic skin and the **default fallback** when no specific aesthetic (dashboard, enterprise, editorial, clean) fits. It defines a polished, business-ready look that works for most contexts. Load alongside `frontend-design:frontend-design`.

## When to Use
- Default fallback when no other aesthetic is a clear fit
- Business tools and internal applications
- Multi-purpose interfaces that don't lean strongly toward any single style
- Presentations, proposals, and general-purpose web applications

## Style Foundations
- **Visual style**: Modern, polished, business-ready. Balanced density -- not cramped, not sparse. Professional and trustworthy.
- **Typography**: Inter (primary body), Geist Sans (display/headings), Geist Mono (code). Scale: mobile-first compact: 12/14/16/20/24/32. Weights: 400 (body), 500 (labels), 600 (headings), 700 (hero).
- **Color tokens**: primary=#1E40AF (professional blue), secondary=#374151 (dark gray), success=#16A34A, warning=#D97706, danger=#DC2626, surface=#FFFFFF, text=#111827, muted=#6B7280
- **Spacing**: 4/8/12/16/24/32. Consistent vertical rhythm. Moderate padding.
- **Light theme by default**: Clean white surface, dark text, blue accents

## Component Styling Rules

**Cards**: Subtle shadow (shadow-sm) + thin border. Rounded-lg. Clean header/body separation. Hover: slight shadow increase.

**Tables**: Standard data table. Header with gray-50 background. Horizontal borders between rows. Sort indicators. Pagination below.

**Buttons**: Primary = professional blue fill. Secondary = gray outline. Destructive = red outline/fill. Consistent sizing across all contexts.

**Forms**: Standard labels above inputs. Full border on input fields. Clear focus ring (blue). Error states with red border + message. Group related fields with section headers.

**Navigation**: Top bar with logo + nav links + user menu. Sidebar for complex apps. Breadcrumbs for depth. Active state = blue underline or background.

**Metrics**: Clean number display. Label above or beside. Trend indicator optional. No flashy animations.

**Modals/Dialogs**: Centered, backdrop blur, rounded-xl. Clear title, body, footer with action buttons right-aligned.

## Design Principles
1. **Nothing flashy, nothing boring.** Polished without being attention-seeking.
2. **Consistency over creativity.** Every component follows the same rules.
3. **Hierarchy through typography and spacing**, not color or decoration.
4. **Business-appropriate.** Would look right in a demo to a VP or a C-suite exec.

## Anti-Generic-AI Checklist
- [ ] Uses Inter/Geist Sans, not default system fonts
- [ ] Professional blue (#1E40AF), not Tailwind's default blue-500
- [ ] Layout has clear structure -- header, content, footer or sidebar, content
- [ ] Consistent spacing rhythm (no random padding values)
- [ ] Looks like a product, not a prototype

## Accessibility
WCAG 2.2 AA. Keyboard-first. Visible focus states. Semantic HTML before ARIA. 44px+ touch targets.

---

### Attribution
Adapted from bergside/awesome-design-skills professional aesthetic (typeui.sh, MIT license). Color tokens and typography updated from original to serve as a generic professional fallback.
