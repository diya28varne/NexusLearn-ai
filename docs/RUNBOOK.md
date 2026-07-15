# Operations Runbook

Quick reference for deploying and operating Smart Virtual Classroom in staging/production.

---

## 1. Deploy API (Docker Compose)

```powershell
# From repo root
copy backend\.env.production.example backend\.env.production
# Edit secrets: JWT_SECRET, LLM_API_KEY, Firebase path

docker compose -f infrastructure/docker/docker-compose.prod.yml up -d --build
docker compose -f infrastructure/docker/docker-compose.prod.yml ps
curl http://localhost:8000/ready
```

### Seed database (first deploy)

```powershell
docker compose -f infrastructure/docker/docker-compose.prod.yml exec api python scripts/seed_database.py
```

---

## 2. Deploy API (Kubernetes)

```bash
# Create secrets (one-time)
kubectl create secret generic smart-classroom-api-secrets \
  --from-literal=JWT_SECRET=<64-char-secret> \
  --from-literal=MONGODB_URI=<atlas-uri> \
  --from-literal=LLM_API_KEY=<key>

kubectl apply -f infrastructure/kubernetes/
kubectl rollout status deployment/smart-classroom-api
kubectl get ingress
```

---

## 3. Health Checks

| Check | Command | Expected |
|-------|---------|----------|
| Liveness | `curl /health` | `status: healthy` |
| Readiness | `curl /ready` | `status: ready` |
| Metrics | `curl /metrics` | Prometheus text |

If `/ready` fails: verify MongoDB connectivity and `MONGODB_URI`.

---

## 4. Common Incidents

### API returns 503 on auth

- **Cause:** Firebase credentials missing or invalid
- **Fix:** Mount credentials; set `FIREBASE_CREDENTIALS_PATH`; ensure `DEV_AUTH_BYPASS=false` only in prod with real Firebase

### AI endpoints timeout

- **Cause:** LLM provider slow or unreachable
- **Fix:** Check `LLM_PROVIDER`, API key, network; fall back to `mock` in staging only
- **Monitor:** Grafana → API latency; `/metrics` histogram

### Dashboard shows stale metrics

- **Cause:** Backend down or CORS mismatch
- **Fix:** Verify `CORS_ORIGINS` includes dashboard URL; check `NEXT_PUBLIC_API_BASE_URL`

### Unity cannot connect

- **Cause:** Wrong API URL in AppConfig or session token expired
- **Fix:** Update `AppConfig.asset` ApiBaseUrl; verify backend `/sessions` returns token

### Quest FPS drops below 72

- **Fix:** Run Phase 7 Quest setup; reduce shadow distance; profile with Unity Profiler
- **Reference:** `docs/PHASE7_HARDENING_DEPLOYMENT.md`

---

## 5. Rollback

### Docker Compose

```powershell
docker compose -f infrastructure/docker/docker-compose.prod.yml down
# Re-deploy previous image tag
docker compose -f infrastructure/docker/docker-compose.prod.yml up -d
```

### Kubernetes

```bash
kubectl rollout undo deployment/smart-classroom-api
```

---

## 6. Backup

- **MongoDB Atlas:** enable continuous backup (production)
- **Docker volumes:** `mongo_prod_data`, `redis_prod_data` — snapshot before major upgrades
- **Secrets:** store in vault; never in git

---

## 7. Monitoring URLs (local stack)

| Tool | URL | Default login |
|------|-----|---------------|
| Grafana | http://localhost:3001 | admin / admin |
| Prometheus | http://localhost:9090 | — |
| API Swagger (dev only) | http://localhost:8000/docs | — |

---

## 8. Load Test Before Release

```powershell
python scripts/load_test_api.py --users 100
```

Review p95 latencies; investigate failures before promoting to production.

---

## 9. Production Checklist

- [ ] `ENVIRONMENT=production`
- [ ] `DEV_AUTH_BYPASS=false`
- [ ] Strong `JWT_SECRET` (32+ chars)
- [ ] Firebase credentials mounted
- [ ] Real LLM provider configured
- [ ] `CORS_ORIGINS` restricted
- [ ] `ENABLE_API_DOCS=false`
- [ ] HTTPS/TLS on ingress
- [ ] CI green on main branch
