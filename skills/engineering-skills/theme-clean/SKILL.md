---
name: theme-clean
description: "Internal sub-skill loaded by frontend-builder at aesthetic selection (Step 7). Do not invoke directly — invoke frontend-builder instead."
user-invocable: true
---

# Clean/Minimal Aesthetic: Design Language Specification

This is an aesthetic skin, not a validation gate. It defines HOW components should look and feel when building minimal, focused interfaces. Load alongside `frontend-design:frontend-design`.

## When to Use
- Simple tools and single-purpose views
- Settings pages, configuration screens
- Utility interfaces where clarity is everything
- Any UI where "less is more" is the design principle

## Style Foundations
- **Visual style**: Minimal, clean. Ample whitespace. Limited color palette. Nothing decorative without function.
- **Typography**: Roboto (primary body), Poppins (display/headings), Inconsolata (code/mono). Scale: 12/14/16/20/24/32. Weights: 400 (body), 500 (labels), 600 (headings).
- **Color tokens**: primary=#3B82F6 (blue), secondary=#8B5CF6 (violet, accent), success=#16A34A, warning=#D97706, danger=#DC2626, surface=#FFFFFF, text=#111827
- **Spacing**: 8pt baseline grid. Generous padding. Clear separation between groups. Whitespace is a design element.
- **Light theme**: White surface, dark text. Blue accent for interactive elements.

## Component Styling Rules

**Cards**: Thin border (1px gray-200), no shadow or very subtle shadow. Rounded-lg. No background fill -- white on white with border separation. Minimal internal padding.

**Buttons**: Primary = blue fill. Secondary = outlined. Ghost/text buttons for tertiary actions. Small, compact sizing. Clear hover/focus states.

**Forms**: Simple input fields with border-bottom or full border. No floating labels. Clear placeholder text. Inline validation.

**Tables**: Minimal chrome. Header row with subtle background. No vertical borders. Clean horizontal rules. Compact row height.

**Navigation**: Simple. Top bar or minimal sidebar. No elaborate menus. Direct links. Active state = underline or subtle background.

**Empty States**: Centered illustration (optional) + helpful text + primary CTA. No noise.

**Loading**: Simple spinner or skeleton. No elaborate animations.

## Design Principles
1. **Remove before adding.** If something can be removed without loss of function, remove it.
2. **One primary action per view.** Make it obvious. Everything else is secondary.
3. **Whitespace is intentional.** It separates, groups, and gives the eye room to breathe.
4. **Color is meaning.** Blue = interactive. Green = success. Red = danger. Gray = neutral. No decorative color.

## Anti-Generic-AI Checklist
- [ ] Uses Roboto/Poppins, not default system fonts
- [ ] Blue accent is specific (#3B82F6), not random Tailwind blue
- [ ] Whitespace is intentional and consistent, not accidental
- [ ] Page has a clear visual focal point (not everything equally weighted)
- [ ] Feels designed with restraint, not empty from laziness

## Accessibility
WCAG 2.2 AA. Keyboard-first. Visible focus states. Semantic HTML. Reduced-motion support. 44px+ touch targets.

---

### Attribution
Adapted from bergside/awesome-design-skills clean aesthetic (typeui.sh, MIT license).
