# Tempo – UI/UX Wireframes

## Figma
**Figma file:** [Tempo – UI/UX Prototype on Figma](https://www.figma.com/design/jp3iMouZWuAqwpzmYL84kM)

Set link permission to **Anyone with the link – can view** in Figma so the instructor and team can open it. The colour and text tokens are listed in [FIGMA_SPEC.md](docs/ui-ux/FIGMA_SPEC.md), the written specification in [UI_UX.md](docs/ui-ux/UI_UX.md), and exports of the running screens in [docs/ui-ux/screens](docs/ui-ux/screens).

## Design Direction
- **Layout:** Desktop-first web application. A slim top bar (brand, current project, language control, user) sits above the content, and a floating dock at the bottom carries the navigation as icons, with the label of the current page open and a tooltip on hover. The content column is up to 1240 px wide; on a phone the dock scrolls sideways and the tables scroll inside their cards.
- **Theme:** Near-black green background (`#050D0B`), cards as translucent white at 3.5% with a 10% white border, teal primary accent (`#2DD4BF`), progress in a `#22D3EE` to `#34D399` gradient.
- **One loud colour:** coral red (`#F87171`) belongs to the critical path and to overloaded members, and nothing else uses it.
- **Status Badges:** `To Do` (muted), `In Progress` (amber `#FBBF24`), `Blocked` (orange `#FB923C`), `Completed` (green `#34D399`), `Critical` (coral), `Near-critical` (amber), `Late` (coral).
- **Text:** `#F4FBF8` on the background, muted `#8FA6A0` for labels and hints. Manrope for Latin, Cairo for Arabic.
- **Language:** one control in the top bar (`EN` / `عربي`), floating on the two sign-in pages. The page reloads in the chosen language with `dir="rtl"` and a mirrored layout, and the reader lands back on the same page. Numbers stay in Latin digits in both languages.
- **Focus:** the forecast is the first thing on the page, then the chain of tasks that decides it, then the people carrying the work.

## Screens

### 1. Sign in
Two panels side by side in one frame, `1.06fr` and `0.94fr`, minimum height `min(680px, 100vh - 84px)`, with the language control floating in the corner.
- **Story panel** (left in English, right in Arabic, separated from the form by a hairline and a soft glow): a headline set large ("One delay moves the deadline"), one supporting line that says what Tempo reads and what it shows, three feature chips (`Critical path`, `Workload bottlenecks`, `Delay forecast`), and a credibility line stating that every forecast is 1,000 simulated runs of the reader's own plan.
- **Chart in the story panel:** four captioned bars stepping down and to the right, the first three in teal shades, the last one coral (running late), and a dashed green line at the right edge for the deadline. A caption above it ("Your plan, task by task, up to the deadline") and a legend under it: Tasks, Running late, Deadline. In Arabic the chart is mirrored.
- **Form panel:** Tempo logo, the flash area, Email and Password fields, the Sign in button, and the line "New here? Create an account".
- **Small screens:** the panels stack, the story panel on top with the chart capped in height, and the divider turns horizontal.

### 2. Create account
The same split frame and the same story panel, so the two entry pages read as one product. The form asks for Name, Email and Password (hint: at least 6 characters) and has "Already registered? Sign in".

### 3. All projects
Page head, then two cards side by side.
- **Your projects:** table with Name, Starts, Deadline, Tasks and Your role, each name linking to that project's overview. An empty state invites the first project.
- **New project:** name, optional description, start date, deadline, and a Days off select (Friday and Saturday, Saturday and Sunday, or work every day), then Create project.

### 4. Overview
- **Forecast banner** across the top: a status title and one line of detail on the left, four facts on the right (Original plan, Forecast, Deadline, Likely range as P50 to P90). The start edge is green, amber or coral with the state, so the page answers "are we going to make it" before anything else is read.
- **Four stat cards:** tasks completed out of the total, critical tasks, near-critical tasks (slack 1 to 2 days), overloaded members.
- **Progress card:** the overall percentage and one bar.
- **Two cards:** Critical path, a list of the tasks that move the finish with their dates and days; and Workload, one bar per member against their limit, coral when over.
- **Tasks most likely to cause trouble:** a table of the top five by risk score, with assignee, slack, status and the risk badge. Critical rows carry a coral edge, near-critical an amber one.
- Empty state when the project has no tasks, with a link to add the first one.

### 5. Tasks and dependencies
- Manager-only buttons to the Plan and Advisor pages above the page head.
- **Add a task**, a collapsible panel (open when the project is empty): title, description, expected days, best case, worst case, priority, status, assignee, skill needed, progress and revised days. A hint explains that empty best and worst cases mean 20% faster to 50% slower.
- **All tasks:** table of Task (with a Critical or Near-critical badge), Assignee, Days, Priority, Status, Done, Slack, Waits for, Risk and actions. Above it a status filter and a search box that work in the browser. Rows are marked critical or near-critical along the start edge, and a cancelled task is struck through. Actions are Edit (or "Update progress" for a member on their own task) and Delete behind a confirmation.
- **Dependencies:** the list of "this task waits for that task" pairs with a Remove button, and a form with two selects and Add dependency. A hint says that with no dependencies every task could start on day 1.

### 6. Task edit
The same fields as Add a task, filled in, with Save changes, Cancel and a Review work link. A member without task management rights sees only the fields they own: status, progress and revised days, with a hint to enter the new total when the task runs longer than planned.

### 7. Board
- A help panel that explains the board in plain language (four columns, what each one means, what a coral edge, an amber edge and a Late tag say) and remembers whether the reader closed it.
- An "Only my tasks" toggle, then four columns: To Do, In Progress, Blocked, Completed, each with a count.
- Each card: title, priority badge, Critical or Near-critical badge, Late badge when past its due date, skill badge, planned start and finish, due date, progress bar with the percentage, and the assignee with an avatar initial. A move menu on the card does what dragging does, for touch and keyboard.
- A card can be dragged only by the manager or by its own assignee; the page says so when a move is refused, and a small toast confirms the save.

### 8. Schedule
- Three stat cards: forecast duration, forecast finish, critical tasks.
- **Timeline:** a Gantt drawn as SVG, one row per task, with the critical tasks in coral, near-critical in amber, the rest in teal, slack drawn as a dashed extension, progress inside the bar, and the deadline as a dashed green line. The legend names all six marks.
- **Dependency graph:** the DAG below it, from the same data.
- **Critical path method table:** task, days, ES, EF, LS, LF, slack, start date, finish date and the critical badge, with a one-line explanation of the letters under the table.

### 9. Team
One table, one row per member: name, email and role; job title and duties; skills with their level (x/5); commitment points in a coloured badge; who can replace them (the chosen backup, or a suggestion from matching skills with a coverage percentage); an access summary (manage tasks, see the whole project, see reports); remaining work; and the workload limit, editable inline by the manager. A hint explains that commitment starts at 100 and only moves when the manager approves it.
Managers get an **Add a teammate** card: account email and a workload limit.

### 10. Member profile
- **Job card:** job title, what exactly the person works on, and, for the person themselves, a switch for their own daily emails. The manager also sets the workload limit, chooses who covers for them, and switches access on or off: see the whole project, see What-if and Report, manage tasks.
- **Skills card:** the list with a 1 to 5 level, the manager's rating control, a Remove button, and an Add a skill form. A hint says 1 is learning, 3 is solid, 5 is expert, and that the levels decide who takes over late work.

### 11. Performance
- **Commitment points:** a table of name, job, points badge, rating and pending change, with a hint on how late and on-time work move the score (0 to 100, at most 20 per task).
- **Late work to hand over** (manager): one block per overdue task with how many working days late it is and the skill it needs, then the ranked candidates, each with skill level, points and free days, a "Not enough free time" badge when the move would overload them, and a Hand over button.
- **Suggested changes:** the pending point changes with the reason and the points; the manager can edit the number and approve or dismiss, the member sees what is waiting.
- **Salary deductions:** a manager form with person, optional task, amount, currency and a note, then Record and notify. The table lists the date, person, task, amount, note and status, with Cancel on a confirmed deduction. A hint says Tempo only keeps the record and sends the notice, and that company policy and local labour rules come first.
- **History:** approved and dismissed changes.

### 12. What-if and risk
- **What if a task slips?** Three rows of task and extra days, so three delays can be tested at once, then Run what-if. The result compares the current forecast with the forecast under the delay, as a day number and a date, and then says in a sentence whether the delay was absorbed by slack, how many working days the project moves, which tasks became critical, and how far past the deadline the new finish sits. A hint confirms the saved plan has not changed.
- **Chance of finishing on time:** the percentage large, the number of runs next to it, four cards (P50 even odds, P80 safe bet, P90 very safe, and the plan with no surprises), a histogram of the simulated finish days with the late runs in coral, and the axis from the earliest to the latest simulated finish.
- **Tasks that most often decide the finish:** the share of runs each task sat on the longest chain.
- **Rebalance the workload:** each suggestion names the task and both people with the reason, and offers Accept and Dismiss to the manager. When a move would break the schedule, the page says who is still over and suggests raising a limit or cutting scope instead.

### 13. Report
A printable page: Print or save as PDF and Download CSV at the top, then the forecast banner with the four facts and the progress, the critical path as an ordered list with dates and owners, the workload bottlenecks as sentences, and the full assignments table with task, assignee, status, days, start, finish, slack and risk. Printing hides the navigation and the buttons. The empty state says there is nothing to report yet.

### 14. Notifications
- **Email status:** a Ready or Not set up badge, the mail host in use, Send alerts now and Send a test email to me, the counts of sent, waiting for setup and failed, and a line that nothing is ever sent twice.
- **How to set up email:** a collapsible block with the Gmail App Password steps and the `TEMPO_SMTP_*` environment variables, plus the note that `python notify.py` sends the daily alerts on its own.
- **Recent emails:** a table of when, to, type (assignment, daily summary, deadline warning, late task, manager summary, client deadline, points, deduction, test), subject and status with the error underneath.

### 15. Plan (manager)
A card with the project description, a size select (small, medium, large) and Suggest a plan, with a hint that building the plan can take up to 30 seconds. The result is an editable table: a checkbox to include the task, its title, days, assignee and which earlier rows it waits for, then a checkbox to set the suggested deadline, the date itself, and Add the selected tasks.

### 16. Advisor (manager)
The rule-based suggestions as a list, each linking to the task it is about. Under them an optional question field, a note that member and task names are sent to Google Gemini, and an AI suggestions button with the numbered answer below it.

### 17. Review
- **Acceptance criteria:** the manager writes one criterion per line and saves; the member reads the list.
- **Submission:** a public GitHub repository link or a Google Drive link, or a file from the computer (PDF, Word, a zip of the project, a code file), then Analyze.
- **Result cards:** the estimate as a percentage with the state and the method used, the link and the date, a "Check this" warning when the member's own figure and the estimate differ by more than 20 points, every criterion with met, partial or missing and the evidence found, the summary, and, for the manager, an approved progress field with Approve and Reject.

### 18. My tasks
Four stat cards (Overdue, Due today, This week, Completed), then the same tasks grouped under those headings plus Later. Each card carries the title with a Critical badge, the project link, the planned dates, a progress bar, a Submit work link, and three quick actions: Start now, +25% progress and Mark done. An empty state explains that tasks appear here when a manager assigns them.

### 19. Error pages
One card, centred: the status code in large type, a plain sentence in the reader's language ("This page does not exist", "You do not have access to this page", or the expired-session message), and a button back to the projects page.

## Low-Fidelity Layout Sketches

### Sign in
```text
+-----------------------------------------------------------------------+
|  EN / عربي                                                            |
| +---------------------------------+ +-------------------------------+ |
| | One delay moves the deadline    | | Tempo                         | |
| |                                 | |                               | |
| | Tempo reads your tasks,         | | Email    [______________]     | |
| | dependencies and days off...    | | Password [______________]     | |
| |                                 | |                               | |
| | [Critical path] [Bottlenecks]   | | [       Sign in        ]      | |
| | [Delay forecast]                | |                               | |
| |                                 | | New here? Create an account   | |
| | Every forecast is 1,000 runs... | |                               | |
| |                                 | |                               | |
| | Your plan, task by task         | |                               | |
| | #########                       | |                               | |
| |   #########                     | |                               | |
| |     #########                   | |                               | |
| |       ###########  | deadline   | |                               | |
| | Tasks  Late  Deadline           | |                               | |
| +---------------------------------+ +-------------------------------+ |
+-----------------------------------------------------------------------+
```

### Overview
```text
+-----------------------------------------------------------------------+
| Tempo   [Capstone v]                      EN / عربي   [J] John  out   |
|                                                                       |
| +-- forecast banner (green edge) -----------------------------------+ |
| | We finish 2 days before the deadline    Original plan  Day 24     | |
| | The plan has 1 day of slack left.       Forecast       Day 22     | |
| |                                         Deadline       26 Dec     | |
| |                                         Likely range   20-26 Dec  | |
| +-------------------------------------------------------------------+ |
| [5 / 16 tasks] [4 critical] [3 near-critical] [1 overloaded]          |
| Overall progress 42%  [###############........................]       |
| +-- Critical path --------+ +-- Workload --------------------------+  |
| | DB schema   06-08 Dec   | | Hussien 14d at once / 10d limit      |  |
| | CPM engine  08-13 Dec   | | [##########################] over    |  |
| | UI wiring   13-17 Dec   | | Abdelaziz 6d / 10d                   |  |
| +-------------------------+ +--------------------------------------+  |
| Tasks most likely to cause trouble                                    |
| Task            Assignee   Slack  Status       Risk                   |
| CPM engine      John         0d   In Progress  High 82                |
|       [projects] [my tasks] [overview] [tasks] [board] ...            |
+-----------------------------------------------------------------------+
```

### Schedule
```text
+-----------------------------------------------------------------------+
| Tempo / Schedule                  [24 days] [22 Dec] [4 critical]     |
| +-- Timeline -------------------------------------------------------+ |
| | DB schema      [======]                                           | |
| | CPM engine        [=========]                                     | |
| | UI wiring                 [======]          |  deadline           | |
| | Legend: critical  near-critical  room to slide  slack  progress   | |
| +-------------------------------------------------------------------+ |
| +-- Dependency graph -----------------------------------------------+ |
| | [DB] --> [CPM] --> [UI]      [Auth] --> [UI]                      | |
| +-------------------------------------------------------------------+ |
| Critical path method table                                            |
| Task       Days  ES  EF  LS  LF  Slack  Start     Finish   Badge      |
| DB schema    3    0   3   0   3    0    Mon 07    Wed 09   Critical   |
+-----------------------------------------------------------------------+
```

### What-if and risk
```text
+-----------------------------------------------------------------------+
| Tempo / What-if and risk                                              |
| +-- What if a task slips? ------------------------------------------+ |
| | Task [ CPM engine  v]  Extra days [ 3 ]                           | |
| | Task [ (another)   v]  Extra days [   ]                           | |
| | [ Run what-if ]                                                   | |
| | Current forecast      With the delay                              | |
| | Day 22                Day 25 (+3)                                 | |
| | The project finishes 3 working days later, 2 days past deadline.  | |
| +-------------------------------------------------------------------+ |
| +-- Chance of finishing on time ------------------------------------+ |
| | 38%   of 1,000 runs finished by 26 Dec                            | |
| | [P50 24] [P80 27] [P90 29] [Plan 22]                              | |
| |   |  | ||||  |||  |    <- coral bars are the late runs            | |
| +-------------------------------------------------------------------+ |
| Rebalance the workload                                                |
| Move "Docs" from Hussien to Abdelaziz   [Accept] [Dismiss]            |
+-----------------------------------------------------------------------+
```

## Screen Coverage
Exported screens of the running application are in [docs/ui-ux/screens](docs/ui-ux/screens):

| # | Screen | File |
|---|---|---|
| 01 | Sign in | `01-login.jpg` |
| 02 | Create account | `02-register.jpg` |
| 03 | All projects | `03-projects.jpg` |
| 04 | Overview | `04-dashboard.jpg` |
| 05 | Tasks and dependencies | `05-tasks.jpg` |
| 06 | Board | `06-board.jpg` |
| 07 | Schedule | `07-schedule.jpg` |
| 08 | What-if and risk | `08-simulator.jpg` |
| 09 | Team | `09-team.jpg` |
| 10 | Report | `10-report.jpg` |
| 11 | My tasks | `11-my-tasks.jpg` |
| 12 | Task edit | `12-task-edit.jpg` |

Member profile, Performance, Notifications, Plan, Advisor, Review and the error pages are built and share the same tokens; they still need an export and a Figma frame.

## Lab 2 Story Mapping

| Story | Screen in the running app |
|---|---|
| US-01 Log in | Sign in, Create account |
| US-02 Create a project | All projects |
| US-03 to US-06 Tasks, progress, delete, dependencies | Tasks and dependencies, Task edit |
| US-07 Dependency graph | Schedule |
| US-08 CPM table | Schedule |
| US-09 Workload bottlenecks | Overview, Team |
| US-10 Delay simulation | What-if and risk |
| US-11 Reassignment recommendations | What-if and risk, Performance |
| US-12 Project report | Report |

## Prototype Checklist
- [x] Every screen uses the near-black green, teal and coral palette from `app/static/style.css`.
- [x] Arabic and English both designed, with the right-to-left mirror checked on the sign-in split and the tables.
- [ ] Link the interactive prototype flows in Figma: `Sign in -> All projects -> Overview -> Tasks -> Board`, `Overview -> Schedule -> What-if -> Report`, and `My tasks -> Review`.
- [ ] Add frames for the remaining screens listed above.
- [ ] Confirm the Figma link at the top of this document points at the file the team is editing, and keep [FIGMA_LINK.md](docs/ui-ux/FIGMA_LINK.md) in step with it.
