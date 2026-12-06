# Tempo - Figma Spec

How to build the Figma file from the real app. All values come from `app/static/style.css`.

## 1. Fast way (screens as reference)
1. In Figma create a file named **Tempo - UI/UX Prototype**, one Page called **Screens**.
2. Drag all PNGs from `docs/ui-ux/screens/` into the page (they are 1440 px wide, exported at 2x).
3. Use them as a trace: rebuild each screen with Frames (1440 x 900, desktop) using the tokens below.
4. Link frames with the Prototype tab (Login -> Projects -> Dashboard -> Tasks / Board / Schedule / Simulator / Team / Report).
5. Share: **Anyone with the link - can view**, then paste the link in `FIGMA_LINK.md`.

## 2. Colour styles
| Name | Value | Use |
|---|---|---|
| bg | `#050D0B` | Page background (near-black green) |
| surface | white 3.5% | Cards |
| sunken | `#081411` at 85% | Bars and panels |
| line | white 10% | Borders |
| line-strong | `#2DD4BF` at 40% | Focus / active border |
| text | `#F4FBF8` | Main text |
| muted | `#8FA6A0` | Secondary text |
| accent (teal) | `#2DD4BF` | Links, active nav, progress |
| accent-dark | `#14B8A6` | Hover |
| critical (red) | `#F87171` | Critical path, errors, overloaded |
| near-critical (amber) | `#FBBF24` | Slack 1-2 days, warnings |
| success (green) | `#34D399` | Completed |
| orange | `#FB923C` | Extra warning |
| gradient | `#22D3EE` -> `#34D399` at 135 deg | Progress bars, logo |

## 3. Text styles
Font: **Manrope** (400, 500, 600, 700, 800). Arabic text uses **Cairo**.
| Style | Size / weight |
|---|---|
| H1 | 28 / 800, line 1.2 |
| H2 | 17 / 700 |
| H3 | 15 |
| Body | 15 / 400, line 1.6 |
| Small | 13 |

## 4. Shape
Radius: 8 (buttons, chips), 10-12 (cards, inputs), 20 (side panel and floating nav), 50% (avatars). Shadow on hover: `0 8 22 rgba(0,0,0,.35)`.

## 5. Components to create
Button (primary / ghost), Input, Select, Badge (Critical, Near-critical, priority, status, risk), KPI card, Progress bar, Table row (with 3 px left bar: red = critical, amber = near-critical), Task card (Board), Avatar, Floating nav (icons + active label), Flash banner (error / success), Gantt bar, Graph node.

## 6. Screens (frame names = file names)
01 Login, 02 Register, 03 Projects, 04 Dashboard, 05 Tasks, 06 Board, 07 Schedule (Gantt + graph + CPM table), 08 Simulator, 09 Team, 10 Report, 11 My Tasks, 12 Task Edit.
Extra frames worth adding: Arabic (RTL) version of Dashboard, empty states, mobile (390 px) Dashboard.
