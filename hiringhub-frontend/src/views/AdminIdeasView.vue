<script setup>
import { onMounted, ref } from "vue";
import { useRouter } from "vue-router";
import api from "../services/api";

const router = useRouter();
const status = ref("Loading ideas...");

const coreIdeas = [
  "Add a status pipeline: New, Reviewing, Interview, Offer, Hired, Rejected.",
  "Add quick filters by location, role, date, status, and missing declaration.",
  "Add applicant notes with timestamp and reviewer name.",
  "Add rating fields (1-5) for availability, experience, and overall fit.",
  "Add warning chips for critical items (authorization issues, felony details, no transportation).",
  "Add export options for selected applicants (CSV and PDF).",
  "Add interview scheduling fields (date, time, interviewer, outcome).",
  "Add audit history (who viewed, edited, or deleted records and when).",
  "Add role-based access (owner, manager, viewer) scoped by location.",
  "Add saved views for common manager workflows.",
  "Add email/SMS actions with reusable templates.",
  "Add duplicate detection for repeated email/phone submissions."
];

const newIdeas = [
  "Add bulk actions (move status, assign reviewer, archive) for selected applicants.",
  "Add SLA timers (time in stage) to flag stale applications.",
  "Add a compare view to review multiple applicants side by side.",
  "Add location-specific hiring checklists per role.",
  "Add configurable knockout questions with auto-disqualify rules.",
  "Add attachment support for resumes, certifications, and IDs.",
  "Add manager task queue (call backs, interviews to schedule, references pending).",
  "Add webhook integrations for Slack/Teams hiring notifications.",
  "Add anonymized review mode to reduce bias during first-pass screening.",
  "Add auto-archive and retention policies for old applicant records."
];

async function ensureSession() {
  try {
    await api.get("/admin/session");
    return true;
  } catch (error) {
    router.push({ name: "admin-login" });
    return false;
  }
}

function goToApplicants() {
  router.push({ name: "admin-applicants" });
}

async function logout() {
  try {
    await api.post("/admin/logout");
  } finally {
    router.push({ name: "admin-login" });
  }
}

onMounted(async () => {
  const ok = await ensureSession();
  status.value = ok ? "" : status.value;
});
</script>

<template>
  <section class="page-card">
    <div class="top-row">
      <h1>Ideas</h1>
      <div class="top-actions">
        <button class="secondary-btn" @click="goToApplicants">Back to Applicants</button>
        <button class="secondary-btn" @click="logout">Sign Out</button>
      </div>
    </div>

    <p v-if="status" class="muted">{{ status }}</p>

    <template v-else>
      <h3>Current Ideas</h3>
      <ul>
        <li v-for="item in coreIdeas" :key="item">{{ item }}</li>
      </ul>

      <h3>AI Integrations and Scaleability</h3>
      <ul>
        <li v-for="item in newIdeas" :key="item">{{ item }}</li>
      </ul>
    </template>
  </section>
</template>
