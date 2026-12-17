# Responsive and visual accessibility audit
Automated checks (Playwright, real Chromium) run against the demo data. Tools are in `frontend/e2e/`:
`audit_app.py <role> <widths>` (sideways scroll, element overflow, tap targets of at least 44px), `stress.py` (large text plus high contrast on phones), `contrast.py` (text contrast, includes a self-test that fails if the checker stops working).

## Result of the last run
| Check | Scope | Result |
|---|---|---|
| Sideways scrolling, overflowing elements, tap targets under 44px | 224 page loads: public (8 pages), learner (13), employer (5), admin (6), each at 360, 390, 430, 768, 1024, 1280 and 1440 px | 0 problems |
| Large text + high contrast on phones | 10 learner pages at 360 and 390 px | 0 problems |
| Text contrast (WCAG AA: 4.5:1, 3:1 for large text) | 29 page-and-mode checks in light, dark and high-contrast | 0 failures |

## What these audits found and fixed
- Radio buttons and checkboxes were 13px: now 24px inside a 48px tappable row.
- "Back" links were 20px tall and job-title links 24px: now at least 44px.
- Links were the browser's default blue, unreadable in high contrast: now themed per mode.
- The landing page was a thin hero in a narrow column that did not line up with the navbar and footer: rebuilt as a full page with one shared container.

## Not covered
These are geometry and colour measurements, not human testing. Still to do: screen readers (NVDA, VoiceOver, TalkBack), keyboard-only walk-throughs by real users, low-end phones on slow networks, text spacing and zoom to 200 to 400 percent, and testing with people who have a range of disabilities.

## Added: axe-core
| Check | Scope | Result |
|---|---|---|
| axe-core WCAG 2.2 AA and best-practice rules | 35 pages, all roles, phone width | 0 violations (a skipped heading level on the employer Candidates page was found and fixed) |
