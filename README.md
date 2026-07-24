# Laikipia Track

Rangeland and wildlife monitoring platform for Laikipia North — Sprint 1 MVP.

Built to replace fragmented paper/phone records with one shared system for
wildlife sightings, grazing zones, land degradation reports, and livestock
numbers.

## Features (Sprint 1)

| Story | Route | Who |
|---|---|---|
| Record wildlife sightings (GPS + photo) | `/wildlife` | Ranger |
| Map grazing zones | `/grazing` | Manager |
| Report degraded land | `/degradation` | Pastoralist |
| Track livestock numbers | `/livestock` | Livestock owner |

A dashboard at `/` aggregates counts and recent activity across all four.

## Stack

- **Backend:** Python + Flask
- **Database:** SQLite (file-based, no server setup — `laikipia.db` is
  created automatically on first run)
- **Frontend:** Server-rendered Jinja2 templates, plain CSS/JS (no build step)

## Run it in VS Code

1. Open this folder in VS Code (`File > Open Folder...`).
2. Open a terminal in VS Code (`` Ctrl+` `` / `` Cmd+` ``).
3. Create and activate a virtual environment (recommended):

   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # macOS/Linux:
   source venv/bin/activate
   ```

4. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

5. Run the app:

   ```bash
   python app.py
   ```

6. Open **http://127.0.0.1:5000** in your browser.

The database and uploaded photos are created automatically the first time
you run the app (`laikipia.db` and `static/uploads/`), so there's nothing
else to configure.

### VS Code tip

Install the official **Python** extension, then use the Run/Debug button
(F5) with `app.py` open — VS Code will pick up the virtual environment
automatically once it's selected as the interpreter (bottom-right corner,
or `Ctrl+Shift+P` → "Python: Select Interpreter").

## Project structure

```
laikipia-track/
├── app.py                  # Flask app: routes, DB schema, logic
├── requirements.txt
├── laikipia.db              # created on first run
├── templates/
│   ├── base.html            # shared layout, nav, flash messages
│   ├── index.html           # dashboard
│   ├── wildlife.html
│   ├── grazing.html
│   ├── degradation.html
│   └── livestock.html
└── static/
    ├── css/style.css
    ├── js/script.js
    └── uploads/             # sighting photos, created on first run
```

## Coding style used

- **One file per concern:** all routes and DB logic live in `app.py`;
  each Sprint 1 story gets its own template.
- **Plain SQL over an ORM:** raw `sqlite3` with parameterized queries
  (`?` placeholders) — easy to read, no extra abstraction layer, and
  matches beginner-friendly Python.
- **Server-rendered HTML:** no JS framework or build step, so the whole
  app runs with just `python app.py` — nothing to compile.
- **Consistent naming:** routes and DB tables use the same nouns as the
  user stories (`wildlife_sightings`, `grazing_zones`, `degradation_reports`,
  `livestock_records`) so the backlog maps directly onto the code.
- **Progressive enhancement:** every form works with plain HTML POST
  requests; JS is optional polish (flash-message auto-dismiss only).

## Extending toward the full backlog

The remaining backlog items slot in cleanly:

- **Weather alerts** — add a route that calls a weather API and stores
  alerts in a new `weather_alerts` table.
- **User management** — add Flask-Login and a `users` table with roles
  (ranger, manager, pastoralist, admin, policymaker).
- **Restoration reports** — a report-generation view that aggregates
  `degradation_reports` by status and zone.
- **Dashboards for policymakers** — the current `/` dashboard is the
  starting point; add charts (e.g. Chart.js) once there's more data.
