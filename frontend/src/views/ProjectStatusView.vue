<template>
  <article class="page-card project-page">
    <h1>Project Status</h1>
    <p class="muted">
      Snapshot of delivered scope and remaining work for the El Pueblo Mexican Food hiring app.
    </p>

    <section>
      <h2>Completed So Far</h2>
      <ul>
        <li>Stabilized local frontend and backend execution flow.</li>
        <li>
          Built location search/results UX with map + list behavior and geocode fallback handling.
        </li>
        <li>Connected location-specific "Apply Here" flow to jobs board.</li>
        <li>
          Added jobs listing and full job detail pages for: Prep Cook, Cook, Cashier, Bartender,
          Dishwasher, Busser/Food Runner, and Barback.
        </li>
        <li>Standardized location naming to `El Pueblo Mexican Food - &lt;City&gt;`.</li>
        <li>Implemented route context propagation with `locationId` and `jobSlug`.</li>
        <li>Passed role/location context into application payload submission.</li>
        <li>
          Added role gating so Bartender + Barback only appear for Del Mar and Carmel Valley, with
          direct URL guards for unsupported locations.
        </li>
        <li>Removed map/satellite toggle and Street View pegman from map controls.</li>
        <li>Adjusted job-card layout so "Learn More" alignment is consistent.</li>
        <li>Set "Apply Now" to go directly to application step (login/register deferred).</li>
        <li>Replaced Step 1 with the full requested questionnaire and shift availability fields.</li>
        <li>Replaced legacy brand references with El Pueblo Mexican Food.</li>
        <li>Created readable runbook page at `/runbook`.</li>
        <li>Deployed backend and frontend to production with health verification.</li>
      </ul>
    </section>

    <section>
      <h2>Current Live Endpoints</h2>
      <ul>
        <li>Frontend: `https://budget-54503.web.app`</li>
        <li>Runbook: `https://budget-54503.web.app/runbook`</li>
        <li>Backend: `https://ep-backend-687147701358.us-central1.run.app`</li>
      </ul>
    </section>

    <section>
      <h2>Still To Be Done</h2>
      <ul>
        <li>
          Execute the full production smoke-test matrix from the runbook (search fallback cases,
          mobile/desktop layout checks, marker/label checks, applicant flow).
        </li>
        <li>
          Run production-path validation for `POST /api/applicants` and confirm Firestore records
          are complete and correct for the expanded Step 1 fields.
        </li>
        <li>Decide and implement final authentication strategy (keep deferred or re-enable).</li>
        <li>Add automated frontend and backend test coverage for critical flows.</li>
        <li>Add CI checks so build/test/deploy verification is repeatable.</li>
        <li>Set up monitoring/alerts for Cloud Run 4xx/5xx, latency, and failed applicant writes.</li>
        <li>Capture release metadata in the runbook release log template per deployment.</li>
        <li>
          Perform a final content QA pass (copy consistency, field labels, required validations,
          edge-case form behavior).
        </li>
      </ul>
    </section>
  </article>
</template>
