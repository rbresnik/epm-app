<template>
  <article class="page-card runbook-page">
    <h1>Release Checklist and Rollback Plan</h1>
    <p class="muted">
      This runbook is for Firebase Hosting, Cloud Run, and Firestore production operations.
    </p>

    <section>
      <h2>Scope</h2>
      <ul>
        <li>Frontend: Firebase Hosting (`budget-54503`, `https://budget-54503.web.app`)</li>
        <li>
          Backend: Cloud Run (`ep-backend`, region `us-central1`,
          `https://ep-backend-687147701358.us-central1.run.app`)
        </li>
        <li>Database: Firestore (`budget-54503`)</li>
      </ul>
    </section>

    <section>
      <h2>1) One-time Setup (confirm before first release)</h2>
      <ul>
        <li>`gcloud auth login` and `gcloud config set project budget-54503`</li>
        <li>`firebase login` and `firebase use budget-54503`</li>
        <li>Cloud Run service name is `ep-backend` (verify in console/CLI)</li>
        <li>
          Required env vars are documented and managed:
          <ul>
            <li>Frontend: `VITE_API_BASE_URL`, `VITE_GOOGLE_MAPS_API_KEY`</li>
            <li>
              Backend: `CORS_ORIGINS`, Firebase credentials (`GOOGLE_APPLICATION_CREDENTIALS` or
              workload identity)
            </li>
          </ul>
        </li>
        <li>
          Keep an ops note with current stable versions:
          <ul>
            <li>Last good Cloud Run revision</li>
            <li>Last good Firebase Hosting release</li>
          </ul>
        </li>
      </ul>
    </section>

    <section>
      <h2>2) Release Safety Rules</h2>
      <ul>
        <li>Never deploy frontend and backend changes together if they are not backward compatible</li>
        <li>Deploy backend first, validate, then frontend</li>
        <li>Keep API contracts additive when possible (no breaking field removals in same release)</li>
        <li>Avoid destructive Firestore changes during traffic-serving windows</li>
        <li>Do not proceed if smoke tests fail; rollback immediately</li>
      </ul>
    </section>

    <section>
      <h2>3) Pre-Release Checklist (every release)</h2>
      <ul>
        <li>Working tree clean or intended changes only</li>
        <li>Branch up to date with target base</li>
        <li>Frontend build passes:</li>
      </ul>
      <pre><code>cd frontend
npm ci
npm run build</code></pre>
      <ul>
        <li>Backend local sanity check passes:</li>
      </ul>
      <pre><code>cd backend
pip install -r requirements.txt
python app.py
# GET /api/ping returns {"message":"pong"}</code></pre>
      <ul>
        <li>Confirm production env values:</li>
      </ul>
      <pre><code>VITE_API_BASE_URL points to Cloud Run /api
Maps key restrictions still valid for Hosting domain</code></pre>
      <ul>
        <li>Identify and record current stable versions before deployment:</li>
      </ul>
      <pre><code>gcloud run revisions list --service ep-backend --region us-central1 --format="table(metadata.name,status.conditions[0].status,metadata.creationTimestamp)"
firebase hosting:releases:list --site budget-54503</code></pre>
    </section>

    <section>
      <h2>4) Staged Deployment Procedure</h2>
      <h3>4.1 Deploy backend (Cloud Run) first</h3>
      <ol>
        <li>Build/deploy a new revision.</li>
      </ol>
      <pre><code>gcloud run deploy ep-backend --source backend --region us-central1 --allow-unauthenticated</code></pre>
      <ol start="2">
        <li>Verify health immediately.</li>
      </ol>
      <pre><code>curl https://ep-backend-687147701358.us-central1.run.app/api/ping</code></pre>
      <ol start="3">
        <li>Verify critical endpoint behavior (`POST /api/applicants`) and Firestore write.</li>
        <li>If healthy, continue. If not, rollback backend (Section 6.2).</li>
      </ol>

      <h3>4.2 Deploy frontend (Firebase Hosting)</h3>
      <ol>
        <li>Build frontend.</li>
      </ol>
      <pre><code>cd frontend
npm ci
npm run build</code></pre>
      <ol start="2">
        <li>Optional safer preview deploy and validation.</li>
      </ol>
      <pre><code>firebase hosting:channel:deploy preprod --site budget-54503</code></pre>
      <ol start="3">
        <li>Promote to production.</li>
      </ol>
      <pre><code>firebase deploy --only hosting --project budget-54503</code></pre>
      <ol start="4">
        <li>If healthy, complete release. If not, rollback frontend (Section 6.1).</li>
      </ol>
    </section>

    <section>
      <h2>5) Post-Deploy Smoke Tests (must pass)</h2>
      <ul>
        <li>`https://budget-54503.web.app` loads without console errors</li>
        <li>`/location-search` renders City + ZIP single-line flow</li>
        <li>
          `/location-results` shows map + location list correctly:
          <ul>
            <li>Desktop: list left, map right</li>
            <li>Mobile: map top, locations below</li>
          </ul>
        </li>
        <li>
          Search checks:
          <ul>
            <li>Valid geocode case</li>
            <li>Geocode failure fallback case</li>
            <li>ZIP fallback `92027`</li>
            <li>Broad SD ZIP fallback (`919xx`, `920xx`, `921xx`)</li>
            <li>City fallback (`Chula Vista` + one additional city)</li>
          </ul>
        </li>
        <li>
          Marker and label checks:
          <ul>
            <li>Custom marker icon present</li>
            <li>La Jolla label shows `El Pueblo Mex`</li>
          </ul>
        </li>
        <li>Backend checks: `/api/ping` healthy and `/api/applicants` write/read works</li>
        <li>CORS works from Hosting origin to Cloud Run</li>
        <li>No unexpected spike in 4xx/5xx in Cloud Run logs</li>
      </ul>
    </section>

    <section>
      <h2>6) Rollback Plan</h2>
      <h3>6.1 Frontend rollback (Firebase Hosting)</h3>
      <p>Use when UI behavior regresses but backend is healthy.</p>
      <pre><code>firebase hosting:releases:list --site budget-54503
firebase hosting:clone budget-54503:&lt;GOOD_VERSION_ID&gt; budget-54503:live</code></pre>
      <p>Verify home page and search/results behavior. Target rollback time: 5-10 minutes.</p>

      <h3>6.2 Backend rollback (Cloud Run)</h3>
      <p>Use when API errors or latency regress after backend deploy.</p>
      <pre><code>gcloud run revisions list --service ep-backend --region us-central1
gcloud run services update-traffic ep-backend --region us-central1 --to-revisions &lt;GOOD_REVISION&gt;=100</code></pre>
      <p>
        Verify `GET /api/ping` and critical API paths. Target rollback time: 3-8 minutes.
      </p>

      <h3>6.3 Full-stack rollback order</h3>
      <ol>
        <li>Roll back backend first (restore API compatibility)</li>
        <li>Roll back frontend second</li>
        <li>Re-run smoke tests in Section 5</li>
      </ol>
    </section>

    <section>
      <h2>7) Rollback Triggers (execute immediately)</h2>
      <p>Rollback if any of the following occurs for more than 5 minutes:</p>
      <ul>
        <li>API error rate materially above baseline</li>
        <li>`POST /api/applicants` failures in production path</li>
        <li>Map/search flow broken for common user paths</li>
        <li>CORS failures between Hosting and Cloud Run</li>
        <li>White-screen/app boot failures in production</li>
      </ul>
    </section>

    <section>
      <h2>8) Firestore Data Safety Guidance</h2>
      <ul>
        <li>Treat Firestore schema changes as separate releases when possible</li>
        <li>Prefer additive changes (new fields) over destructive changes</li>
        <li>
          If a migration is needed:
          <ol>
            <li>Run backward-compatible code first</li>
            <li>Migrate data</li>
            <li>Remove legacy paths in a later release</li>
          </ol>
        </li>
      </ul>
    </section>

    <section>
      <h2>9) Release Log Template</h2>
      <ul>
        <li>Date/time</li>
        <li>Release owner</li>
        <li>Git commit</li>
        <li>Backend revision before/after</li>
        <li>Hosting version before/after</li>
        <li>Smoke test result</li>
        <li>Rollback required (Y/N)</li>
        <li>Incident notes</li>
      </ul>
    </section>
  </article>
</template>
