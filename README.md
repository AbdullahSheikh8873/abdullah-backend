# abdullah-backend

Task Manager API: Python Flask + Gunicorn, PostgreSQL. The `tasks` table is created automatically on the first request, so no separate migration step is needed.

## Endpoints
`GET /api/live`, `GET /api/health` (checks the database), `GET/POST /api/tasks`, `PATCH/DELETE /api/tasks/{id}`

## Environment variables
`DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`

## Pipeline (Jenkinsfile)
Checkout, validate, deploy to the backend EC2 over SSH (docker build/run with an env file), smoke test `/api/health`.

## Jenkins credentials needed (names only)
`ec2-ssh-key`, `backend-host`, `db-host`, `db-name`, `db-user`, `db-password`
