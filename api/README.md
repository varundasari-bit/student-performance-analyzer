# API

Local JSON API served by `backend/server.py`:

- `GET /api/state` — personal profile, settings, and assessment history
- `POST /api/profile` — create the single personal profile (`{"name":"Student"}`)
- `PUT /api/profile` — update that profile's name
- `POST /api/profile/assessments` — save dated marks (`{"date":"YYYY-MM-DD","marks":[80,90]}`)
- `PUT /api/settings` — update subjects, relative weights, grade boundaries, and pass mark

The API enforces a single-profile workflow and delegates persistent storage to SQLite in `database/`.
