<script setup>
import { computed, onMounted, reactive, ref } from "vue";
import { useRouter } from "vue-router";
import api from "../services/api";

const router = useRouter();
const applicants = ref([]);
const status = ref("Loading applicants...");
const isLoading = ref(true);
const statusFilter = ref("All");
const savingById = reactive({});
const locationSavingById = reactive({});
const locationDraftById = reactive({});

const statusOptions = ["New", "Reviewing", "Interview", "Offer", "Hired", "Rejected"];
const visibleStatusOptions = computed(() =>
  statusFilter.value === "All" ? statusOptions : [statusFilter.value]
);

function normalizeLocationKey(value) {
  return String(value || "")
    .trim()
    .replace(/^El Pueblo Mexican Food & Bar - /, "")
    .replace(/^El Pueblo Mexican Food - /, "")
    .toLowerCase();
}

function getSelectedLocationLabel(applicant) {
  if (applicant.selectedReviewLocationName) {
    return applicant.selectedReviewLocationName;
  }

  const draftKey = locationDraftById[applicant.id];
  if (!draftKey) {
    return "Not selected";
  }

  const match = (applicant.appliedLocations || []).find(
    (location) => normalizeLocationKey(location) === draftKey
  );
  return match || "Not selected";
}

const applicantsByStatus = computed(() => {
  const grouped = Object.fromEntries(statusOptions.map((value) => [value, []]));

  for (const applicant of applicants.value) {
    const normalized = statusOptions.includes(applicant.status) ? applicant.status : "New";
    applicant.status = normalized;

    if (statusFilter.value !== "All" && statusFilter.value !== normalized) {
      continue;
    }

    grouped[normalized].push(applicant);
  }

  return grouped;
});

async function ensureSession() {
  try {
    await api.get("/admin/session");
    return true;
  } catch (error) {
    router.push({ name: "admin-login" });
    return false;
  }
}

async function loadApplicants() {
  const ok = await ensureSession();
  if (!ok) {
    return;
  }

  try {
    const { data } = await api.get("/admin/applicants");
    applicants.value = (Array.isArray(data) ? data : []).map((item) => ({
      ...item,
      status: statusOptions.includes(item.status) ? item.status : "New"
    }));
    applicants.value.forEach((applicant) => {
      const applied = Array.isArray(applicant.appliedLocations) ? applicant.appliedLocations : [];
      const saved = normalizeLocationKey(applicant.selectedReviewLocationName || applicant.selectedReviewLocationId || "");
      const matched = applied.find((location) => normalizeLocationKey(location) === saved);
      locationDraftById[applicant.id] = matched ? normalizeLocationKey(matched) : saved;
    });
    status.value = applicants.value.length ? "" : "No applicants found yet.";
  } catch (error) {
    status.value = "Could not load applicants.";
  } finally {
    isLoading.value = false;
  }
}

function openApplicant(id) {
  router.push({ name: "admin-applicant-detail", params: { id } });
}

function goToIdeas() {
  router.push({ name: "admin-ideas" });
}

async function saveStatus(applicant) {
  const id = applicant.id;
  if (!id) {
    return;
  }

  savingById[id] = true;
  try {
    await api.patch(`/admin/applicants/${encodeURIComponent(id)}`, {
      status: applicant.status
    });
  } catch (error) {
    status.value = `Could not update status for ${applicant.fullName || "applicant"}.`;
    await loadApplicants();
  } finally {
    savingById[id] = false;
  }
}

async function saveLocation(applicant) {
  const id = applicant.id;
  if (!id) {
    return;
  }

  const selectedKey = String(locationDraftById[id] || "").trim();
  const selectedLocation = (Array.isArray(applicant.appliedLocations) ? applicant.appliedLocations : [])
    .map((name) => ({ key: normalizeLocationKey(name), name: String(name || "").trim() }))
    .find((entry) => entry.key === selectedKey);

  if (!selectedKey || !selectedLocation) {
    status.value = `Choose a valid location for ${applicant.fullName || "applicant"}.`;
    return;
  }

  locationSavingById[id] = true;
  try {
    await api.patch(`/admin/applicants/${encodeURIComponent(id)}`, {
      selectedReviewLocationId: selectedLocation.key,
      selectedReviewLocationName: selectedLocation.name
    });
    status.value = `Saved review location for ${applicant.fullName || "applicant"}.`;
    await loadApplicants();
  } catch (error) {
    status.value = `Could not save review location for ${applicant.fullName || "applicant"}.`;
    await loadApplicants();
  } finally {
    locationSavingById[id] = false;
  }
}

async function logout() {
  try {
    await api.post("/admin/logout");
  } finally {
    window.localStorage.removeItem("hiringhubSessionToken");
    router.push({ name: "admin-login" });
  }
}

onMounted(loadApplicants);
</script>

<template>
  <section class="page-card">
    <div class="top-row">
      <h1>Applicants</h1>
      <div class="top-actions">
        <button class="secondary-btn" @click="goToIdeas">Ideas</button>
        <button class="secondary-btn" @click="logout">Sign Out</button>
      </div>
    </div>

    <label for="status-filter">Filter by Status</label>
    <select id="status-filter" v-model="statusFilter" class="status-filter-select">
      <option value="All">All</option>
      <option v-for="option in statusOptions" :key="option" :value="option">{{ option }}</option>
    </select>

    <p v-if="status" class="muted">{{ status }}</p>

    <div v-if="!isLoading && applicants.length">
      <section v-for="statusKey in visibleStatusOptions" :key="statusKey" class="status-section">
        <h3>{{ statusKey }}</h3>
        <p v-if="!applicantsByStatus[statusKey].length" class="muted">No applicants in this status.</p>

        <div v-else class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Name</th>
                <th>Role</th>
                <th>Review Location</th>
                <th>Applied Locations</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="applicant in applicantsByStatus[statusKey]"
                :key="applicant.id"
                class="click-row"
                @click="openApplicant(applicant.id)"
              >
                <td>{{ applicant.fullName || "-" }}</td>
                <td>{{ applicant.jobTitle || "-" }}</td>
                <td @click.stop class="review-location-cell">
                  <select
                    v-model="locationDraftById[applicant.id]"
                    :disabled="locationSavingById[applicant.id]"
                    @change="saveLocation(applicant)"
                  >
                    <option value="">Select location</option>
                    <option
                      v-for="location in (applicant.appliedLocations || [])"
                      :key="location"
                      :value="String(location || '').trim().toLowerCase()"
                    >
                      {{ location }}
                    </option>
                  </select>
                  <div class="muted location-selected-note">
                    {{
                      applicant.selectedReviewLocationName
                        ? `${applicant.selectedReviewLocationName}`
                        : locationDraftById[applicant.id]
                          ? `${applicant.appliedLocations?.find((location) => normalizeLocationKey(location) === locationDraftById[applicant.id]) || "Not selected"}`
                          : "Not selected"
                    }}
                  </div>
                </td>
                <td class="locations-cell">
                  <ul v-if="Array.isArray(applicant.appliedLocations) && applicant.appliedLocations.length" class="location-list">
                    <li v-for="location in applicant.appliedLocations" :key="location">{{ location }}</li>
                  </ul>
                  <span v-else>{{ applicant.applyingLocation || "-" }}</span>
                </td>
                <td @click.stop>
                  <select
                    v-model="applicant.status"
                    :disabled="savingById[applicant.id]"
                    @change="saveStatus(applicant)"
                  >
                    <option v-for="option in statusOptions" :key="option" :value="option">{{ option }}</option>
                  </select>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="mobile-applicant-list">
          <article v-for="applicant in applicantsByStatus[statusKey]" :key="applicant.id" class="mobile-applicant-card">
            <div class="mobile-card-header" @click="openApplicant(applicant.id)">
              <div>
                <div class="mobile-card-name">{{ applicant.fullName || "-" }}</div>
                <div class="mobile-card-role">{{ applicant.jobTitle || "-" }}</div>
              </div>
              <span class="mobile-card-status">{{ applicant.status }}</span>
            </div>

            <div class="mobile-card-grid">
              <div class="mobile-card-field">
                <div class="mobile-card-label">Review Location</div>
                <select
                  v-model="locationDraftById[applicant.id]"
                  :disabled="locationSavingById[applicant.id]"
                  @change="saveLocation(applicant)"
                  @click.stop
                >
                  <option value="">Select location</option>
                  <option
                    v-for="location in (applicant.appliedLocations || [])"
                    :key="location"
                    :value="String(location || '').trim().toLowerCase()"
                  >
                    {{ location }}
                  </option>
                </select>
                <div class="muted location-selected-note">{{ getSelectedLocationLabel(applicant) }}</div>
              </div>

              <div class="mobile-card-field">
                <div class="mobile-card-label">Applied Locations</div>
                <ul v-if="Array.isArray(applicant.appliedLocations) && applicant.appliedLocations.length" class="location-list">
                  <li v-for="location in applicant.appliedLocations" :key="location">{{ location }}</li>
                </ul>
                <span v-else>-</span>
              </div>

              <div class="mobile-card-field">
                <div class="mobile-card-label">Status</div>
                <select
                  v-model="applicant.status"
                  :disabled="savingById[applicant.id]"
                  @change="saveStatus(applicant)"
                  @click.stop
                >
                  <option v-for="option in statusOptions" :key="option" :value="option">{{ option }}</option>
                </select>
              </div>
            </div>
          </article>
        </div>
      </section>
    </div>
  </section>
</template>

<style scoped>
.locations-cell {
  min-width: 300px;
  white-space: normal;
}

.review-location-cell {
  min-width: 240px;
}

.location-list {
  margin: 0;
  padding-left: 1.1rem;
}

.location-selected-note {
  margin-top: 0.35rem;
  font-size: 1rem;
  font-weight: 800;
  color: #dc2626;
  letter-spacing: 0.01em;
}

table {
  table-layout: fixed;
}

th:nth-child(1),
td:nth-child(1) {
  width: 22%;
}

th:nth-child(2),
td:nth-child(2) {
  width: 18%;
}

th:nth-child(3),
td:nth-child(3) {
  width: 24%;
}

th:nth-child(4),
td:nth-child(4) {
  width: 24%;
}

th:nth-child(5),
td:nth-child(5) {
  width: 12%;
}

.mobile-applicant-list {
  display: none;
}

.mobile-applicant-card {
  border: 1px solid #f1b7b7;
  border-radius: 12px;
  padding: 0.9rem;
  background: #ffffff;
  margin-top: 0.85rem;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.08);
}

.mobile-card-header {
  display: flex;
  align-items: start;
  justify-content: space-between;
  gap: 0.75rem;
  cursor: pointer;
}

.mobile-card-name {
  font-size: 1rem;
  font-weight: 800;
  color: #111111;
}

.mobile-card-role {
  margin-top: 0.15rem;
  color: #4b5563;
  font-size: 0.9rem;
}

.mobile-card-status {
  border-radius: 999px;
  background: #111111;
  color: #ffffff;
  padding: 0.25rem 0.6rem;
  font-size: 0.78rem;
  font-weight: 700;
  white-space: nowrap;
}

.mobile-card-grid {
  display: grid;
  gap: 0.85rem;
  margin-top: 0.8rem;
}

.mobile-card-field {
  display: grid;
  gap: 0.35rem;
}

.mobile-card-label {
  font-weight: 700;
  color: #111111;
  font-size: 0.92rem;
}

@media (max-width: 760px) {
  .table-wrap {
    display: none;
  }

  .mobile-applicant-list {
    display: block;
  }
}
</style>
