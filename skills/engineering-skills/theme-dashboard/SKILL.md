---
name: theme-dashboard
description: "Internal sub-skill loaded by frontend-builder at aesthetic selection (Step 7). Do not invoke directly — invoke frontend-builder instead."
user-invocable: true
---

# Dashboard Aesthetic: Design Language Specification

This is an aesthetic skin, not a validation gate. It defines HOW components should look and feel when building dashboard-style interfaces. Load this alongside the `frontend-design:frontend-design` skill: frontend-design:frontend-design says WHICH component to use, this aesthetic says HOW it should look.

## When to Use
- PRISM dashboards and data-heavy views
- Monitoring and analytics screens
- Admin panels with metrics and charts
- Any interface where users need to scan multiple data points at a glance

## Style Foundations
- **Visual style**: Modern, clean, cloud-platform aesthetic (Heroku/Vercel/GitHub inspired), dark theme, subtle gradients, soft shadows, glass-like panels, rounded components
- **Typography**: IBM Plex Sans (primary + display), IBM Plex Mono (code). Scale: 12/14/16/20/24/32. Weights: 400 (body), 500 (labels), 600 (headings), 700 (hero metrics).
- **Color tokens**: primary=#0C5CAB, secondary=#0a4a8a, success=#10b981, warning=#f59e0b, danger=#ef4444, surface=#09090b, text=#fafafa
- **Spacing**: 8pt baseline grid
- **Dark theme by default**: Light surfaces are the exception, not the rule

## Component Styling Rules

**Cards**: Glass-like panels with subtle border (1px rgba white 5-10%), rounded-xl, backdrop-blur if overlapping content. Hover: slight elevation increase. No heavy drop shadows.

**Tables**: Compact rows, alternating row backgrounds with subtle opacity differences. Sticky headers. Monospace numbers for alignment. Row hover highlight.

**Metrics/Stats**: Large hero numbers (32-40px, font-weight 700). Trend indicators (up/down arrows with success/danger colors). Sparkline charts inline where possible.

**Charts**: Dark backgrounds, bright data colors with good contrast against surface. Grid lines at 10% opacity. Tooltips with glass-panel styling. Legend below or inline, never floating.

**Navigation**: Sidebar-first layout. Collapsible. Active state with primary color left border or background tint. Icons + text labels (not icon-only except on collapse).

**Badges/Status**: Pill-shaped. Use color tokens: success for healthy/active, warning for degraded, danger for error/critical. Always pair color with text label (accessibility).

## Anti-Generic-AI Checklist
- [ ] Not default Tailwind gray -- uses the defined color tokens
- [ ] Glass panels have actual backdrop-blur, not just a gray background
- [ ] At least one distinctive visual element (gradient accent, animated metric, custom chart styling)
- [ ] Typography uses IBM Plex Sans, not the default system font
- [ ] Dark theme is intentional, not just "bg-gray-900 text-white"

## Accessibility
WCAG 2.2 AA. Keyboard-first interactions. Visible focus states (primary color ring). Semantic HTML before ARIA. Reduced-motion support. 44px+ touch targets. High-contrast mode support. Color never sole indicator of state.

---

### Attribution
Adapted from bergside/awesome-design-skills dashboard aesthetic (typeui.sh, MIT license).
