# Phase 7 — Hardening & Deployment

Production-ready security, container images, CI/CD, load testing, Quest performance profiling, and monitoring.

## Backend Hardening

### Security

| Control | Implementation |
|---------|----------------|
| Production config validation | `Settings.validate_production_security` blocks weak JWT, dev bypass, mock LLM |
| Security headers | `SecurityHeadersMiddleware` (HSTS, X-Frame-Options, nosniff) |
| CORS | Explicit origin list; methods/headers restricted |
| API docs | Disabled when `ENVIRONMENT=production` or `ENABLE_API_DOCS=false` |
| Metrics | Prometheus at `/metrics` (excluded from public schema) |

### Health probes

| Path | Use |
|------|-----|
| `GET /health` | Liveness — process up |
| `GET /ready` | Readiness — MongoDB ping |

### New env vars

```env
ENABLE_METRICS=true
ENABLE_API_DOCS=true
```

Production template: `backend/.env.production.example`

## Docker

### Development (MongoDB + Redis only)

```powershell
docker compose -f infrastructure/docker/docker-compose.dev.yml up -d
```

### Full staging stack

```powershell
copy backend\.env.production.example backend\.env.production
docker compose -f infrastructure/docker/docker-compose.prod.yml up -d --build
```

| Service | URL |
|---------|-----|
| API | http://localhost:8000 |
| Web dashboard | http://localhost:3000 |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3001 (admin/admin) |

## Kubernetes

Manifests in `infrastructure/kubernetes/`:

- `api-deployment.yaml` — 2 replicas, liveness/readiness probes
- `api-service.yaml` — ClusterIP
- `ingress.yaml` — TLS for `api.virtualcampus.ai`
- `configmap.example.yaml` — non-secret config

```bash
kubectl apply -f infrastructure/kubernetes/configmap.example.yaml
kubectl apply -f infrastructure/kubernetes/api-deployment.yaml
kubectl apply -f infrastructure/kubernetes/api-service.yaml
kubectl apply -f infrastructure/kubernetes/ingress.yaml
```

## CI/CD

GitHub Actions workflows:

| Workflow | Trigger | Actions |
|----------|---------|---------|
| `.github/workflows/ci.yml` | Push/PR to main | pytest, Docker build, Next.js build, pip audit |
| `.github/workflows/deploy-staging.yml` | Tag `v*.*.*` or manual | Push API image to GHCR |

## Load Testing

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload

# Separate terminal
python scripts/load_test_api.py --base-url http://localhost:8000 --token dev-token --users 50
```

Tests: `/health`, `/courses`, `/analytics/overview`, `/ai/chat`, `/sessions`

Target: p95 &lt; 500ms for read endpoints; AI chat p95 &lt; 8s with mock provider.

## Unity — Quest Performance

### Scripts

| Script | Purpose |
|--------|---------|
| `QuestPerformanceBootstrap` | 72 FPS target, quality tuning for Android VR |
| `PerformanceMonitor` | FPS overlay + sub-threshold warnings |

### Editor setup

**Smart Virtual Classroom → Apply Quest Performance (Phase 7)**

Adds components to `[Managers]` and updates `AppConfig` (72 FPS, overlay enabled).

### Profiling checklist

1. Build **Android** (Quest) from Unity
2. Enter **Tech Lab** scene in headset
3. Watch FPS overlay — target **≥ 72 FPS** sustained
4. If below 60: reduce shadow distance, enable occlusion culling, simplify materials

## User Acceptance Testing (UAT)

- [ ] Student enters campus via Unity Bootstrap → Main Tower portal
- [ ] Lecture Hall: whiteboard draw + media display
- [ ] AI Tutor: chat + quiz in VR
- [ ] Tech Lab: 5 objects explain + logic gate simulation
- [ ] Web dashboard: metrics match API, Enter → creates session
- [ ] Progress page shows weak areas after quiz
- [ ] `/ready` returns 200 when MongoDB up
- [ ] Production `.env` passes config validation

## Runbook

See [`docs/RUNBOOK.md`](RUNBOOK.md) for incident response and deployment procedures.

## Tests

```powershell
cd backend
pytest -v   # includes Phase 7 production config + /ready tests
```

**19 tests** expected after Phase 7.
