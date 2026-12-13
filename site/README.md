# Horus CPU Scheduling Simulator — Website files

This is the standalone browser version of the Horus CPU Scheduling Simulator. It runs as a static site and does not need Python packages, a backend, or an API key.

## Open it in VS Code

Open this `site` folder in VS Code and launch `index.html` with the Live Server extension. You can also run:

```bash
python -m http.server 8000 --directory .
```

Then open `http://localhost:8000`. The original Horus University logo is in `assets/horus_university_logo.png`.

## Files

- `index.html` — Arabic RTL page layout and sections
- `styles.css` — responsive visual design
- `scheduler.js` — scheduling algorithms, validation and metrics (pure logic, tested with Node)
- `charts.js` — dependency-free SVG bar charts for average WT and average TAT (comparison page)
- `app.js` — page behaviour: inputs, Gantt chart, results tables, and comparison
- `assets/horus_university_logo.png` — original university logo
- `.nojekyll` — keeps GitHub Pages serving this static folder directly

The simulator supports FCFS, non-preemptive SJF, preemptive SRTF, non-preemptive and preemptive Priority, and Round Robin. Waiting time is calculated as `WT = TAT − BT`; turnaround time is `TAT = CT − AT`.

Priority is optional and is never invented: it is required only for the Priority algorithms, and the comparison page skips them when a process has no priority. Averages are shown rounded to two decimals together with the exact fraction when they are not whole numbers. Run the tests with `node tests/test_site_scheduler.js` from the project root.

The comparison page shows two bar charts (average WT and average TAT) built from the same `schedule()` results as the table. They refresh automatically after any change to the processes, the quantum or the example, and after running the simulation.

