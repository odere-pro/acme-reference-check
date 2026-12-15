---
description: "The motion rules of odere_ds: short transitions from the duration tokens, no motion for decoration and a full stop for the reduced motion setting."
tags: [docs, design]
timestamp: 2026-12-15T13:54:58Z
---

# Motion

**Bottom line:** use motion only to show a change of state. Take each time from a `duration` token and each curve from `easing.standard`. When the reader sets the reduced motion setting, the page has no motion.

## Why

Motion can help the reader see what changed. Too much motion stops the reader and can make some readers ill. A time from a token keeps each transition the same.

## How

### Tokens

| Token | Use |
|---|---|
| `duration.fast` | The change of colour, border or ground of a control on hover and on focus |
| `duration.bar` | The change of a bar value. No component of the package uses it yet |
| `easing.standard` | The curve of a new transition. `Button` uses the default curve of the browser |

- Do not write a time or a curve in a component. Use a token, or no curve.
- `Button` is the reference: it changes `border-color`, `background` and `color` in `duration.fast`.

### Rules

- Move only colour, opacity and transform. Do not move a width, a height or a margin, because the page then moves the content around it.
- Do not loop an animation. Do not start an animation that the reader did not cause.
- Do not flash content more than 3 times in one second (Web Content Accessibility Guidelines (WCAG) 2.3.1).
- A state change does not wait for the motion. The new state is true at the start of the transition.
- The scroll behaviours (`behaviours/progress.ts` and `behaviours/scrollspy.ts`) set a value or a mark. They do not animate.

### Reduced motion

- `theme/base.css` stops each transition and each animation when the reader sets `prefers-reduced-motion: reduce`. It also turns off the smooth scroll.
- Do not override this rule in a component.
- Check each change with the reduced motion setting on. The page must show each state with no motion.
