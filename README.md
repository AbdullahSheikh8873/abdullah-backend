# abdullah-backend

Task Manager API (D4.3): Python Flask served by Gunicorn in a Docker container, storing tasks in PostgreSQL (RDS). The `tasks` table is created automatically on the first request, so there is no separate migration step.

Related repos: `abdullah-infra`, `abdullah-ansible`, `abdullah-frontend`.

## Endpoints
- `GET /api/live` process is up
- `GET /api/health` checks the database connection (200 when connected)
- `GET /api/tasks`, `POST /api/tasks`
- `PATCH /api/tasks/{id}`, `DELETE /api/tasks/{id}`

## Prerequisites
- Docker (to run locally) and a reachable PostgreSQL
- For the pipeline: the DevOps Jenkins from `abdullah-ansible`, and the backend EC2 and RDS from `abdullah-infra`

## Environment variables (names only)
`DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`

## Run locally
```bash
docker build -t task-backend .
docker run -p 5000:5000 \
  -e DB_HOST=<host> -e DB_PORT=5432 -e DB_NAME=<db> -e DB_USER=<user> -e DB_PASSWORD=<password> \
  task-backend
curl http://localhost:5000/api/health
```

## Pipeline (Jenkinsfile)
Create a Jenkins Pipeline job from this repo with **Poll SCM** (`H/2 * * * *`).
Stages: checkout, validate, deploy to the backend EC2 over SSH (docker build and run; the DB settings go to a root-only env file on the server, never on a command line), smoke test `/api/health` (expects 200).

Why polling and not a webhook: the Jenkins port (8080) is open only to the owner's IP, so GitHub cannot call it. Polling is allowed by the brief.

## Jenkins credentials needed (names only)
- `ec2-ssh-key` (SSH username with private key, user `ubuntu`)
- `backend-host`, `db-host`, `db-name`, `db-user`, `db-password` (Secret text)
