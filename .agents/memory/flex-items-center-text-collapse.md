---
name: Flex items-center width collapse bug
description: A flex container using flex-col + items-center (or items-center inherited at the active breakpoint) can shrink a nested row containing wrapping text down to roughly one word's width, breaking paragraph layout.
---

Symptom: a paragraph inside a flex row (icon + `<p>`) renders with every
word on its own line, stacked vertically, as if the container were only
~20-40px wide, even though sibling elements and the parent both appear
full-width.

Root cause pattern observed: the outer container was `flex flex-col ...
items-center` (column direction with `items-center` applied at the same
breakpoint). In column flex layout, `align-items` controls the CROSS axis
(horizontal), so `items-center` makes children shrink-to-fit horizontally
instead of stretching to the container's width. For a nested row containing
a wrapping `<p>`, this shrink-to-fit sizing can collapse to far narrower
than expected in some engines, producing the one-word-per-line effect.
Toggling `max-w-*`/`min-w-0` utilities on the paragraph or its wrapper did
NOT fix it — the fix that worked was removing `items-center` from the
column-direction container entirely and switching the outer wrapper from
flex to a plain block layout (`space-y-*` for vertical spacing, with each
row inside its own `flex` div that does not itself carry `items-center` at
a column-direction breakpoint).

**Why:** worth remembering because the fix looks unrelated to the symptom
(the bug presents as a text-wrapping/width issue, but the real cause is
`align-items` on the flex-col parent), and several plausible-looking fixes
(`max-w-2xl`, `min-w-0`, `w-full` on the child) did not resolve it.

**How to apply:** if a flex child containing paragraph text collapses to
an unreasonably narrow width, check whether an ancestor is `flex-col` with
`items-center` (or another non-stretch `align-items`) applied at the same
breakpoint, and prefer removing it (or switching that section to block +
`space-y` layout) over patching the child's width utilities.
