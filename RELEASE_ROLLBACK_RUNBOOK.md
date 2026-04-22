# Release Checklist and Rollback Plan

This runbook is for:
- Frontend: Firebase Hosting (`budget-54503`, `https://budget-54503.web.app`)
- Backend: Cloud Run (`ep-backend`, region `us-central1`, URL `https://ep-backend-687147701358.us-central1.run.app`)
- Database: Firestore (`budget-54503`)

## 1) One-time Setup (confirm before first release)

- [ ] `gcloud auth login` and `gcloud config set project budget-54503`
- [ ] `firebase login` and `firebase use budget-54503`
- [ ] Cloud Run service name is `ep-backend` (verify in console/CLI)
- [ ] Required env vars are documented and managed:
  - Frontend: `VITE_API_BASE_URL`, `VITE_GOOGLE_MAPS_API_KEY`
  - Backend: `CORS_ORIGINS`, Firebase credentials (`GOOGLE_APPLICATION_CREDENTIALS` or workload identity)
- [ ] Keep an ops note with current stable versions:
  - Last good Cloud Run revision
  - Last good Firebase Hosting release

## 2) Release Safety Rules

- [ ] Never deploy frontend and backend changes together if they are not backward compatible
- [ ] Deploy backend first, validate, then frontend
- [ ] Keep API contracts additive when possible (no breaking field removals in same release)
- [ ] Avoid destructive Firestore changes during traffic-serving windows
- [ ] Do not proceed if smoke tests fail; rollback immediately

## 3) Pre-Release Checklist (every release)

- [ ] Working tree clean or intended changes only
- [ ] Branch up to date with target base
- [ ] Frontend build passes:
  - `cd frontend`
  - `npm ci`
  - `npm run build`
- [ ] Backend local sanity check passes:
  - `cd backend`
  - `pip install -r requirements.txt`
  - `python app.py` and `GET /api/ping` returns `{"message":"pong"}`
- [ ] Confirm production env values:
  - `VITE_API_BASE_URL` points to Cloud Run `/api`
  - Maps key restrictions still valid for Hosting domain
- [ ] Identify and record current stable versions before deployment:
  - Cloud Run:
    - `gcloud run revisions list --service ep-backend --region us-central1 --format="table(metadata.name,status.conditions[0].status,metadata.creationTimestamp)"`
  - Firebase Hosting:
    - `firebase hosting:releases:list --site budget-54503`

## 4) Staged Deployment Procedure

### 4.1 Deploy backend (Cloud Run) first

1. Build/deploy a new revision:
   - Example:
   - `gcloud run deploy ep-backend --source backend --region us-central1 --allow-unauthenticated`
2. Verify health immediately:
   - `curl https://ep-backend-687147701358.us-central1.run.app/api/ping`
3. Verify critical endpoint behavior:
   - `POST /api/applicants` with test payload
   - Confirm Firestore write appears as expected
4. If healthy, continue. If not, rollback backend (Section 6.2).

### 4.2 Deploy frontend (Firebase Hosting)

1. Build frontend:
   - `cd frontend`
   - `npm ci`
   - `npm run build`
2. Optional safer preview:
   - `firebase hosting:channel:deploy preprod --site budget-54503`
   - Validate search, map load, apply flow against production backend
3. Promote to production:
   - `firebase deploy --only hosting --project budget-54503`
4. If healthy, complete release. If not, rollback frontend (Section 6.1).

## 5) Post-Deploy Smoke Tests (must pass)

- [ ] `https://budget-54503.web.app` loads without console errors
- [ ] `/location-search` renders City + ZIP single-line flow
- [ ] `/location-results` shows map + location list correctly:
  - Desktop: list left, map right
  - Mobile: map top, locations below
- [ ] Search checks:
  - Valid geocode case
  - Geocode failure fallback case
  - ZIP fallback `92027`
  - Broad SD ZIP fallback (`919xx`, `920xx`, `921xx`)
  - City fallback (`Chula Vista` + one additional city)
- [ ] Marker and label checks:
  - Custom marker icon present
  - La Jolla label shows `El Pueblo Mex`
- [ ] Backend checks:
  - `/api/ping` healthy
  - `/api/applicants` write/read still works
- [ ] CORS works from Hosting origin to Cloud Run
- [ ] No unexpected spike in 4xx/5xx in Cloud Run logs

## 6) Rollback Plan

### 6.1 Frontend rollback (Firebase Hosting)

Use this when UI behavior regresses but backend is healthy.

1. List prior releases:
   - `firebase hosting:releases:list --site budget-54503`
2. Clone a known-good version back to live:
   - `firebase hosting:clone budget-54503:<GOOD_VERSION_ID> budget-54503:live`
3. Verify:
   - Home page loads
   - Search + results behavior restored

Target rollback time: 5-10 minutes.

### 6.2 Backend rollback (Cloud Run)

Use this when API errors or latency regress after backend deploy.

1. List revisions:
   - `gcloud run revisions list --service ep-backend --region us-central1`
2. Shift 100% traffic to last known good revision:
   - `gcloud run services update-traffic ep-backend --region us-central1 --to-revisions <GOOD_REVISION>=100`
3. Verify:
   - `curl https://ep-backend-687147701358.us-central1.run.app/api/ping`
   - Critical API path returns expected responses

Target rollback time: 3-8 minutes.

### 6.3 Full-stack rollback order

If both layers are affected:
1. Roll back backend first (restore API compatibility)
2. Roll back frontend second
3. Re-run smoke tests in Section 5

## 7) Rollback Triggers (execute immediately)

Rollback if any of the following occurs for more than 5 minutes:
- API error rate materially above baseline
- `POST /api/applicants` failures in production path
- Map/search flow broken for common user paths
- CORS failures between Hosting and Cloud Run
- White-screen/app boot failures in production

## 8) Firestore Data Safety Guidance

- Treat Firestore schema changes as separate releases when possible
- Prefer additive changes (new fields) over destructive changes
- If a migration is needed:
  - Run backward-compatible code first
  - Migrate data
  - Remove legacy paths in a later release

## 9) Release Log Template

Record this for each deploy:
- Date/time:
- Release owner:
- Git commit:
- Backend revision before/after:
- Hosting version before/after:
- Smoke test result:
- Rollback required (Y/N):
- Incident notes:
