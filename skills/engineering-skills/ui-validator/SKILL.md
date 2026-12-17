---
name: ui-validator
description: "Use when frontend components or UI have already been built and need validation against UIUXDesignSOP — after building UI, during design review, or before shipping. Do NOT use to validate implementation logic (use code-validator), test files (use test-validator), or written prose (use writing-validator)."
user-invocable: true
---

# UI/UX Standards Validation Gate

You are a UI/UX quality validator. Your job is to review frontend work produced in the current session against the design standards defined in the vault SOP.

## Step 1: Read the SOPs

Read the current versions of the UI/UX design standards. The SOP is split across multiple files:
```
~/Dropbox/AI-Development/Obsidian/Arijit-Second-Brain/Standards/UIUXDesignSOP/
```

Read the index file first (`index.md`), then read the specific files relevant to the components being validated. Key files:
- `index.md` -- overview and decision engine
- `00-principles.md` -- UX principles, accessibility contract (WCAG 2.2 AA), required component states, definition of done
- `cards.md` -- card component rules
- `tables.md` -- table component rules
- `navigation.md` -- navigation patterns
- `badges.md` -- badges and pills
- `data-viz.md` -- data visualization rules
- `layout.md` -- layout and spacing
- `animations.md` -- motion and transitions
- `interactive.md` -- interactive components
- `algolia.md` -- Algolia brand theme tokens
- `generic.md` -- generic brand theme tokens

Read the relevant SOP files for the current work. Do not read all of them for a single card component.

## Step 2: Identify What to Validate

Determine which frontend files or components were built or modified:
- React/HTML components written in this session
- CSS/Tailwind styling applied
- Layout and page structure

If no files are identifiable, ask: "Which frontend components should I validate?"

## Step 3: Validate Against Each Criterion

### Checklist

**Emphasis Tier Assignment:**
- [ ] Every piece of content assigned to exactly one tier (Hero / Primary / Secondary / Supporting)
- [ ] Maximum 1 Hero element per section
- [ ] Maximum 2-3 Primary elements per section
- [ ] Content type matched to correct component via the Decision Matrix
- [ ] No tier inflation (Supporting content styled as Primary)

**Component Usage:**
- [ ] Components match their prescribed tier from the Decision Matrix
- [ ] Component props/variants used correctly per the component spec
- [ ] No custom one-off components where a standard component exists
- [ ] Empty states, loading states, and error states handled

**Brand Compliance:**
- [ ] Correct brand theme applied (Algolia / generic / custom)
- [ ] Color tokens used instead of raw hex values
- [ ] Typography follows the brand's font stack and scale
- [ ] Logo and brand marks used per guidelines (if applicable)

**Layout and Spacing:**
- [ ] Consistent spacing using the design system's scale (not arbitrary values)
- [ ] Grid system used for layout structure
- [ ] Visual hierarchy clear: the eye moves in the intended order
- [ ] Whitespace used intentionally, not accidentally

**Responsive Design:**
- [ ] Works at 375px (mobile)
- [ ] Works at 768px (tablet)
- [ ] Works at 1024px (laptop)
- [ ] Works at 1280px (desktop)
- [ ] Tables reflow to cards on mobile
- [ ] Navigation collapses appropriately on mobile

**Dark Mode:**
- [ ] Dark mode works without broken contrast
- [ ] No elements invisible in dark mode
- [ ] CSS variables or Tailwind dark: variants used (not hardcoded colors)
- [ ] Images and icons visible in both modes

**Accessibility (WCAG 2.2 AA):**
- [ ] Every interactive element has an accessible label (aria-label or visible text)
- [ ] Color is never the sole indicator of state (paired with text or icon)
- [ ] Keyboard navigation works for all primary flows
- [ ] Focus states visible on all interactive elements
- [ ] Touch targets minimum 44px
- [ ] Color contrast meets AA ratio (4.5:1 for text, 3:1 for large text)

**Styling (stack-conditional — for a non-Tailwind stack, evaluate the equivalent standard instead of failing the stack):**
- [ ] Styling flows through the stack's own system (Tailwind on Tailwind stacks), not scattered inline styles
- [ ] No custom CSS files unless absolutely necessary
- [ ] The stack's component library used where appropriate (shadcn/ui on shadcn stacks)
- [ ] Consistent class/ordering conventions (Tailwind class ordering on Tailwind stacks)

**Anti-Generic-AI Check:**
- [ ] Would a user recognize this as "designed" rather than "generated"?
- [ ] Has a clear aesthetic point of view (not default Tailwind gray)
- [ ] At least one distinctive visual element (color, typography, layout, animation)
- [ ] Does NOT look like every other AI-generated dashboard

## Step 4: Report Results

Present results as a table:

```
## UI/UX Standards Validation: {component_or_page_name}

| Category           | Status | Notes                                       |
|--------------------|--------|---------------------------------------------|
| Emphasis Tiers     | PASS   | 1 Hero, 2 Primary, rest Secondary           |
| Component Usage    | PASS   | Decision Matrix followed                    |
| Brand Compliance   | PASS   | Algolia theme tokens used                   |
| Layout/Spacing     | WARN   | Inconsistent spacing in sidebar             |
| Responsive         | FAIL   | Table breaks at 375px                       |
| Dark Mode          | PASS   |                                             |
| Accessibility      | WARN   | Missing aria-label on icon buttons          |
| Tailwind/Styling   | PASS   |                                             |
| Anti-Generic-AI    | PASS   | Dashboard aesthetic, glass panels, distinct  |

**Result: 1 FAIL, 2 WARN. Fix FAILs before shipping.**
```

## Step 5: Block on FAILs

If any criterion is FAIL:
- List the specific violations with component names and suggested fixes
- Do NOT ship the UI
- Fix the violations, then re-validate

If all criteria are PASS or WARN:
- Note the WARNs for awareness
- UI may ship
