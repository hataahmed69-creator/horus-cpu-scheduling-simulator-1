# Process Scheduling Simulator — Horus University Egypt (OS Project 2)

A local Streamlit + Plotly dashboard that simulates CPU scheduling, compares algorithms by Waiting Time (WT)
and Turnaround Time (TAT), and shows how each algorithm executes with Gantt charts.

**Public website:** [Open the GitHub Pages simulator](https://hataahmed69-creator.github.io/horus-cpu-scheduling-simulator-1/). Its standalone source files are in `site/` (`index.html`, `styles.css`, `app.js`, and the Horus logo). Open `site/` in VS Code and use the Live Server extension, or run `python -m http.server 8000 --directory site` and visit `http://localhost:8000`.

## Install and run
```bash
pip install -r requirements.txt
python scripts/fetch_logo.py        # saves the official HUE logo to assets/horus_university_logo.png
streamlit run app.py
```
Check the scheduling engine (no UI needed): `python tests/test_scheduler.py`

**Logo.** The app shows the original university logo from `assets/horus_university_logo.png` and never redraws it.
`scripts/fetch_logo.py` downloads the logo used in the header of https://horus.edu.eg/
(`wp-content/uploads/2024/06/Logo-blue.png`) byte-for-byte. If the file is missing the app still runs and shows a notice;
you can also save the official file manually under that name (png, jpg, webp or svg).

## Project structure
```
app.py                    page layout and flow
scheduler/models.py       data classes, algorithm names
scheduler/algorithms.py   FCFS, SJF, SRTF, Priority (NP/P), Round Robin
scheduler/metrics.py      CT, TAT, WT, response, utilization, throughput, comparison tables
scheduler/validation.py   input validation, table/CSV conversion
scheduler/presets.py      lecture presets + lecture reference values
components/               header, styles, inputs, results, charts, guide
scripts/fetch_logo.py     downloads the official logo
tests/test_scheduler.py   lecture references, tie rules, idle, randomized invariants
```

## Algorithms
| Algorithm | Preemptive | Rule |
|---|---|---|
| FCFS | No | Arrival order, then input order |
| SJF / SJN | No | Smallest burst among arrived processes; tie → FCFS/input order |
| SRTF | Yes | Smallest remaining time; preempts only for a *strictly* shorter job |
| Priority (NP) | No | Smallest priority number among arrived processes |
| Priority (P) | Yes | Preempts only for a *strictly* smaller priority number |
| Round Robin | Yes | Up to one quantum per turn; arrivals during a slice join the queue before the preempted process |

**SRTF is the preemptive version of SJF**; non-preemptive SJF/SJN lets the running process finish.
Priority scheduling can starve low-priority processes; **aging** (gradually improving a waiting process's priority) is a
common remedy. It is explained in the app but does not change any result. FCFS can suffer the **convoy effect**.
Smaller Round Robin quanta cause more context switches, and real overhead can increase completion time.

## Formulas and conventions
- TAT = CT − AT · WT = TAT − BT · Response = first CPU start − AT
- CPU utilization = busy time ÷ elapsed time × 100 · Throughput = completed processes ÷ elapsed time
- Elapsed time = 0 → last completion, idle intervals included (shown as "Idle" in the Gantt chart)
- Priority: **smaller number = higher priority**; required only for Priority algorithms; never invented for samples
- Context-switch cost = 0 by default so the lecture results match
- Inputs: AT integer ≥ 0, BT positive integer, unique Process IDs, quantum ≥ 1

## Using the dashboard
1. **Simulation tab:** pick a lecture example (or enter processes, or import a CSV with `Process ID, AT, BT, Priority`),
   choose an algorithm (and quantum for Round Robin), press **Run selected algorithm**.
2. **Comparison tab:** press **Compare compatible algorithms**. Priority algorithms are skipped when priorities are missing.
3. **Algorithm Guide tab:** explanations, formulas and lecture reference values.
Results are marked as outdated if you change the table or settings after a run.

## Lecture examples and reference values
Lecture-provided results (used only to review the calculated output, never as the output):

- **A (all AT 0; BT 6, 8, 7, 3)** — FCFS: order P1 P2 P3 P4, WT 0, 6, 14, 21, TAT 6, 14, 21, 24, avg WT 10.25, avg TAT 16.25.
  SJF: order P4 P1 P3 P2, WT 3, 16, 9, 0, TAT 9, 24, 16, 3, avg WT 7, avg TAT 13.
- **B (SRTF)** — P1 0-2, P2 2-4, P3 4-5, P2 5-7, P4 7-11, P1 11-16; WT 9, 1, 0, 2; TAT 16, 5, 1, 6; avg WT 3, avg TAT 7.
- **C (Priority, all AT 0)** — order P2 P5 P1 P3 P4; WT 6, 0, 16, 18, 1; TAT 16, 1, 18, 19, 6; avg WT 8.2, avg TAT 12
  (preemptive and non-preemptive match).
- **D1, D2** — practice exercises with arrivals; the lectures give no final answers, so results are calculated only.
- **E (BT 24, 3, 3)** — FCFS: WT 0, 24, 27; TAT 24, 27, 30; avg 17 and 27.
  RR q=4: WT 6, 4, 7; TAT 30, 7, 10. RR q=2: WT 6, 6, 7; TAT 30, 9, 10.

Calculated from the lecture's per-process values (not printed as lecture results): RR q=4 avg WT 17/3 = 5.67
(the lecture shows 5.66, a truncation), avg TAT 47/3 = 15.67; RR q=2 avg WT 19/3 = 6.33, avg TAT 49/3 = 16.33.

## Requirement coverage checklist
| Requirement | Where | Status |
|---|---|---|
| FCFS, SJN, Round Robin | `scheduler/algorithms.py` | Implemented; checked by `tests/test_scheduler.py` |
| SJF vs SRTF kept separate and explained | Algorithm selector, Guide tab | Implemented |
| Priority non-preemptive and preemptive | `scheduler/algorithms.py` | Implemented; tie rules tested |
| CT, TAT, WT, Response; averages | `scheduler/metrics.py`, results table | Implemented; tested |
| CPU utilization, throughput, idle handling | `scheduler/metrics.py`, Gantt "Idle" | Implemented; tested |
| Execution examples (A–E) | Lecture examples selector, reference review | Implemented; lecture values verified by tests |
| WT/TAT graphs and dashboard | Comparison tab, overview cards | Implemented, **not yet viewed in a browser** |
| Add/edit/remove processes, validation, CSV | Simulation tab | Implemented, **not yet viewed in a browser** |
| Real HUE logo | `scripts/fetch_logo.py`, `assets/` | Download script provided; file not bundled |

## Scheduling rules and tie-breaking (reviewed)
- **FCFS:** arrival time, then input order.
- **SJF/SJN (non-preemptive):** shortest burst among arrived processes; ties by arrival time, then input order.
- **SRTF (= preemptive SJF):** shortest remaining time; the running process is replaced only by a process with a
  *strictly* smaller remaining time, so a tie keeps the current process. Equal candidates: arrival time, then input order.
- **Priority:** smaller number = higher priority; same tie rules. Preemptive: only a *strictly* higher priority preempts.
- **Round Robin:** FIFO queue, integer quantum >= 1; processes that arrive up to the end of a slice enter the queue
  *before* the unfinished process is put back. Slice boundaries are kept in the Gantt chart.
- **Metrics** come from the final timeline only: CT = end of the last piece, TAT = CT - AT, WT = TAT - BT,
  Response = first start - AT. Averages are exact fractions (sum / n); the screen rounds to 2 decimals and also shows
  the exact fraction (for example 17/3 = 5.67). A built-in check rejects any timeline with gaps, overlaps, early starts
  or wrong burst totals.
- **Rejected input:** burst <= 0 or non-integer, arrival < 0 or non-integer, duplicate/empty Process ID, the reserved ID
  `Idle`, non-integer priority, Priority algorithm without priorities, quantum that is not a whole number >= 1.

## Comparison charts
Two separate bar charts compare **Average WT** and **Average TAT** for every algorithm the data allows
(FCFS, SJF/SJN, SRTF, Priority NP/P when every process has a priority, Round Robin with its quantum in the name,
for example `Round Robin (q=4)`). All algorithms run on the same processes, and the values are the averages returned by the
simulator (`avg = sum of per-process values / number of processes`); nothing is typed into the charts. The lowest bar is green.
- **Streamlit:** Comparison tab, Plotly (`components/charts.py::average_bar_chart`), data from `scheduler.metrics.average_chart_data`.
  The tab recalculates on every change of processes, example or quantum; with invalid data it shows guidance instead of a chart.
- **Static site:** Comparison page, dependency-free SVG (`site/charts.js`), refreshed after every edit, quantum or example
  change and after running the simulation.

## Tests
```bash
python tests/test_scheduler.py      # hand-calculated cases + lecture values + independent tick-by-tick oracle
node tests/test_site_scheduler.js   # the same hand-calculated cases for the static site (site/scheduler.js)
python tests/cross_check_js.py      # Python and JavaScript engines must agree on thousands of random schedules
python tests/test_chart_data.py     # chart data = averages of each algorithm result (hand/independent recomputation)
node tests/test_site_charts.js      # SVG chart builder: proportional bars, labels, escaping, empty values
python tests/e2e_site_charts.py     # needs Playwright: drives the site and compares every bar with the Python engine
```

## Verification status
- Verified by running the tests above: the Python and JavaScript scheduling engines, validation, and the static site's
  main flows in a real browser (Chromium).
- Not verified in the review environment: the Streamlit UI (Streamlit could not be installed there). Run
  `streamlit run app.py` and look through every tab before submitting.
