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
- `app.js` — scheduling algorithms, Gantt chart, per-process metrics, and comparison
- `assets/horus_university_logo.png` — original university logo
- `.nojekyll` — keeps GitHub Pages serving this static folder directly

The simulator supports FCFS, non-preemptive SJF, preemptive SRTF, non-preemptive and preemptive Priority, and Round Robin. Waiting time is calculated as `WT = TAT − BT`; turnaround time is `TAT = CT − AT`.
