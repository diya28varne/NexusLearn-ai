# Deployment Guide

Target deployment architecture for Smart Virtual Classroom. Phase 7 adds production Docker images, Kubernetes manifests, CI/CD, and monitoring.

---

## 1. Environments

| Environment | Purpose | URL Pattern |
|-------------|---------|-------------|
| Local | Developer machines | `localhost:8000`, `localhost:3000` |
| Staging | Integration testing | `staging-api.virtualcampus.ai` |
| Production | Live users | `api.virtualcampus.ai` |

---

## 2. Local Development Stack

### Docker Compose (MongoDB + Redis)

```powershell
docker compose -f infrastructure/docker/docker-compose.dev.yml up -d
cd backend
uvicorn app.main:app --reload
cd web-dashboard
npm run dev
```

### Full local staging stack

```powershell
copy backend\.env.production.example backend\.env.production
docker compose -f infrastructure/docker/docker-compose.prod.yml up -d --build
```

Services: API `:8000`, Dashboard `:3000`, Prometheus `:9090`, Grafana `:3001`

---

## 3. Backend Deployment

### Container Build

Multi-stage production Dockerfile at `backend/Dockerfile`:

- Non-root `app` user
- Health check on `/health`
- 2 uvicorn workers

```powershell
cd backend
docker build -t smart-classroom-api:latest .
```

### Required Environment Variables

See `backend/.env.production.example`. Production validation enforces:

- `DEV_AUTH_BYPASS=false`
- Strong `JWT_SECRET` (32+ characters)
- Real LLM provider (`DEV_AI_MOCK=false`)
- Firebase credentials file present
- Explicit `CORS_ORIGINS`

### Health & Metrics

| Endpoint | Purpose |
|----------|---------|
| `GET /health` | Liveness probe |
| `GET /ready` | Readiness (MongoDB ping) |
| `GET /metrics` | Prometheus scrape target |

---

## 4. Kubernetes

Apply manifests from `infrastructure/kubernetes/`:

```bash
kubectl apply -f infrastructure/kubernetes/configmap.example.yaml
kubectl apply -f infrastructure/kubernetes/api-deployment.yaml
kubectl apply -f infrastructure/kubernetes/api-service.yaml
kubectl apply -f infrastructure/kubernetes/ingress.yaml
```

Deployment includes liveness (`/health`) and readiness (`/ready`) probes.

---

## 5. CI/CD

| Workflow | File | Trigger |
|----------|------|---------|
| CI | `.github/workflows/ci.yml` | Push/PR — pytest, Docker build, dashboard build |
| Staging deploy | `.github/workflows/deploy-staging.yml` | Tags `v*.*.*` — push to GHCR |

---

## 6. Load Testing

```powershell
python scripts/load_test_api.py --base-url http://localhost:8000 --users 50
```

Run before each release. See `docs/PHASE7_HARDENING_DEPLOYMENT.md`.

---

## 7. Unity Client Deployment

### Quest performance (Phase 7)

Unity menu: **Smart Virtual Classroom → Apply Quest Performance (Phase 7)**

- Target 72 FPS
- FPS overlay for profiling
- Android VR quality tuning

### Build targets

| Platform | Distribution |
|----------|--------------|
| Meta Quest | App Lab → Production store |
| PC VR | Steam / standalone |
| Desktop | Development fallback |

Inject `API_BASE_URL` via `AppConfig` — never embed LLM keys in builds.

---

## 8. Web Dashboard Deployment

Docker: `web-dashboard/Dockerfile` (Next.js standalone)

Hosting alternatives: Vercel, Netlify, or behind same ingress as API.

---

## 9. Monitoring

Local stack includes Prometheus + Grafana via `docker-compose.prod.yml`.

| Tool | Purpose |
|------|---------|
| Prometheus | Scrape `/metrics` from API |
| Grafana | Dashboards for latency, request rate |
| Sentry (optional) | Error tracking |

---

## 10. Security Checklist (Production)

- [ ] HTTPS everywhere (TLS 1.2+)
- [ ] Firebase Auth on all protected routes
- [ ] Rate limiting on `/ai/*` endpoints
- [ ] Secrets in vault, not in repo
- [ ] CORS restricted to known origins
- [ ] MongoDB network access restricted to API subnet
- [ ] `ENABLE_API_DOCS=false` in production
- [ ] Regular dependency audits (`pip audit` in CI)

Full runbook: [`docs/RUNBOOK.md`](RUNBOOK.md)

---

## 11. Backup & Recovery

- **MongoDB Atlas:** Continuous backup, point-in-time recovery
- **Media assets:** S3 versioning enabled
- **Disaster recovery RTO:** 4 hours | **RPO:** 1 hour
