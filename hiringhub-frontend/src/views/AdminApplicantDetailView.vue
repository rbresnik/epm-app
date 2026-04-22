<script setup>
import { computed, onMounted, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import api from "../services/api";

const route = useRoute();
const router = useRouter();
const applicant = ref(null);
const status = ref("Loading applicant details...");
const selectedStatus = ref("New");
const isSavingStatus = ref(false);
const selectedReviewLocationKey = ref("");
const isSavingSelectedLocation = ref(false);
const statusOptions = ["New", "Reviewing", "Interview", "Offer", "Hired", "Rejected"];

const fullName = computed(() => {
  if (!applicant.value) return "Applicant";
  const first = (applicant.value.firstName || "").trim();
  const last = (applicant.value.lastName || "").trim();
  const combined = `${first} ${last}`.trim();
  return combined || applicant.value.fullName || "Applicant";
});

function formatValue(value) {
  if (value === null || value === undefined) {
    return "Not provided";
  }
  if (typeof value === "string") {
    const text = value.trim();
    if (!text) {
      return "Not provided";
    }

    // Normalize legacy JSON-like string values such as ["Monday","Tuesday"].
    if (text.startsWith("[") && text.endsWith("]")) {
      try {
        const parsed = JSON.parse(text);
        if (Array.isArray(parsed)) {
          return parsed.length ? parsed.join(", ") : "Not provided";
        }
      } catch (error) {
        // Fall through to plain text if parsing fails.
      }
    }

    return text;
  }
  if (Array.isArray(value)) {
    if (value.every((item) => item && typeof item === "object")) {
      const labels = value
        .map((item) => [item.name, item.address].filter(Boolean).join(" - "))
        .filter(Boolean);
      return labels.length ? labels.join("; ") : "Not provided";
    }
    return value.length ? value.join(", ") : "Not provided";
  }
  if (typeof value === "boolean") {
    return value ? "Yes" : "No";
  }
  if (typeof value === "object") {
    return JSON.stringify(value);
  }

  return String(value);
}

function getAppliedLocationItems(value, primaryLocation) {
  const locations = [];
  const primary = String(primaryLocation || "")
    .trim()
    .replace(/^El Pueblo Mexican Food & Bar - /, "")
    .replace(/^El Pueblo Mexican Food - /, "");
  if (primary) {
    locations.push(primary);
  }

  if (Array.isArray(value)) {
    value.forEach((entry) => {
      if (!entry || typeof entry !== "object") {
        return;
      }

      const name = String(entry.name || "")
        .trim()
        .replace(/^El Pueblo Mexican Food & Bar - /, "")
        .replace(/^El Pueblo Mexican Food - /, "");
      const address = String(entry.address || "").trim();
      const label = [name, address].filter(Boolean).join(" - ");
      if (label && !locations.includes(label)) {
        locations.push(label);
      }
    });
  }

  return locations;
}

function normalizeLocationKey(value) {
  return String(value || "")
    .trim()
    .replace(/^El Pueblo Mexican Food & Bar - /, "")
    .replace(/^El Pueblo Mexican Food - /, "")
    .toLowerCase();
}

function getAppliedLocationCards(source) {
  const locations = [];
  const primaryName = String(source?.applyingLocation || "")
    .trim()
    .replace(/^El Pueblo Mexican Food & Bar - /, "")
    .replace(/^El Pueblo Mexican Food - /, "");

  if (primaryName) {
    locations.push({
      key: String(source?.locationId || "").trim() || normalizeLocationKey(primaryName),
      id: String(source?.locationId || "").trim(),
      name: primaryName,
      address: ""
    });
  }

  const additional = Array.isArray(source?.additionalApplicationLocations) ? source.additionalApplicationLocations : [];
  additional.forEach((entry) => {
    if (!entry || typeof entry !== "object") {
      return;
    }

    const name = String(entry.name || "")
      .trim()
      .replace(/^El Pueblo Mexican Food & Bar - /, "")
      .replace(/^El Pueblo Mexican Food - /, "");
    if (!name) {
      return;
    }

    locations.push({
      key: String(entry.id || "").trim() || normalizeLocationKey(name),
      id: String(entry.id || "").trim(),
      name,
      address: String(entry.address || "").trim()
    });
  });

  return locations.filter((location, index, array) =>
    array.findIndex((item) => item.key === location.key) === index
  );
}

function getLocationReviewCards(source) {
  const reviewMap = source && typeof source.locationReviews === "object" && !Array.isArray(source.locationReviews)
    ? source.locationReviews
    : {};

  return getAppliedLocationCards(source).map((location) => {
    const review = reviewMap[location.key] || reviewMap[normalizeLocationKey(location.name)] || {};
    return {
      ...location,
      status: String(review.status || "Pending"),
      notes: String(review.notes || ""),
      manager: String(review.assignedManager || ""),
      reviewedAt: review.updatedAt || review.reviewedAt || review.interviewingAt || review.rejectedAt || ""
    };
  });
}

const locationReviewCards = computed(() => {
  if (!applicant.value || typeof applicant.value !== "object") {
    return [];
  }

  return getLocationReviewCards(applicant.value);
});

const appliedLocationOptions = computed(() => {
  if (!applicant.value || typeof applicant.value !== "object") {
    return [];
  }

  return getAppliedLocationCards(applicant.value);
});

const selectedReviewLocation = computed(() => {
  const key = String(selectedReviewLocationKey.value || "").trim();
  if (!key) {
    return null;
  }
  return appliedLocationOptions.value.find((location) => location.key === key) || null;
});

function humanizeKey(key) {
  const text = String(key || "")
    .replace(/[_-]+/g, " ")
    .replace(/([a-z])([A-Z])/g, "$1 $2")
    .trim();

  if (!text) {
    return "";
  }

  return text
    .split(/\s+/)
    .map((part) => {
      if (part.toLowerCase() === "id") {
        return "ID";
      }
      return part.charAt(0).toUpperCase() + part.slice(1).toLowerCase();
    })
    .join(" ");
}

const sections = computed(() => {
  if (!applicant.value || typeof applicant.value !== "object") {
    return [];
  }

  const source = applicant.value;
  const row = (label, key, formatter = formatValue) => ({ label, value: formatter(source[key]) });

  return [
    {
      title: "Application Record",
      fields: [
        row("Applicant ID", "id"),
        row("Status", "status"),
        row("Created At", "createdAt"),
        row("Updated At", "updatedAt")
      ]
    },
    {
      title: "Name and Personal Info",
      fields: [
        row("First Name", "firstName"),
        row("Last Name", "lastName"),
        row("Date of Birth", "dateOfBirth"),
        row("Phone", "phone"),
        row("Email", "email"),
        row("Past Names Used", "pastNamesUsed")
      ]
    },
    {
      title: "Address",
      fields: [
        row("Street Address", "streetAddress"),
        row("Apartment/Unit", "apartmentUnit"),
        row("City", "city"),
        row("County", "county"),
        row("State", "state"),
        row("Zip Code", "zipCode"),
        row("Country", "country")
      ]
    },
    {
      title: "Position and Location",
      fields: [
        row("Role Applied For", "jobTitle"),
        row("Job Slug", "jobSlug"),
        {
          label: "Applied Locations",
          value: getAppliedLocationItems(source.additionalApplicationLocations, source.applyingLocation)
        },
        row("Location ID", "locationId"),
        row("Date Available to Start", "availableStartDate"),
        row("Employment Interest", "employmentInterest"),
        row("Desired Hours/Week", "desiredHoursPerWeek"),
        row("Desired Job Type", "desiredJobType")
      ]
    },
    {
      title: "Availability",
      fields: [
        row("Day Shift", "dayShift"),
        row("Night Shift", "nightShift"),
        row("Closing Shift", "closingShift")
      ]
    },
    {
      title: "Work History and References",
      fields: [
        row("Previously Employed Here", "previouslyEmployedHere"),
        row("Previous Employment Dates", "previousEmploymentDates"),
        row("Previously Applied Here", "previouslyAppliedHere"),
        row("Previous Application Date", "previousApplicationDate"),
        row("Previous Employment History", "previousEmploymentHistory"),
        row("Contact Current/Recent Employer", "contactCurrentEmployer"),
        row("References", "references"),
        row("First Job", "firstJob"),
        row("Heard About Job", "heardAboutJob"),
        row("Why Work Here", "whyWorkHere")
      ]
    },
    {
      title: "Compliance and Eligibility",
      fields: [
        row("Felony in Past 7 Years", "felonyInPastSevenYears"),
        row("Felony Details", "felonyDetails"),
        row("Can Perform Essential Functions", "canPerformEssentialFunctions"),
        row("Reliable Transportation", "reliableTransportation"),
        row("Can Meet Attendance Requirements", "canMeetAttendanceRequirements"),
        row("Legal Work Authorization", "legalWorkAuthorization"),
        row("Age 16-17, 18-20, or 21+", "ageRange"),
        row("SMS Consent", "smsConsent"),
        row("Email Language", "emailLanguage")
      ]
    },
    {
      title: "EEO (Step 2)",
      fields: [
        row("Gender", "gender"),
        row("Ethnicity", "ethnicity"),
        row("Step 2 Completed", "step2Completed"),
        row("Step 2 Completed At", "step2CompletedAt")
      ]
    },
    {
      title: "Certification (Step 4)",
      fields: [
        row("Declaration Accepted", "declarationAccepted"),
        row("Declaration Accepted At", "declarationAcceptedAt")
      ]
    },
    {
      title: "Additional Submitted Fields",
      fields: Object.keys(source)
        .filter((key) => ![
          "id",
          "status",
          "createdAt",
          "updatedAt",
          "firstName",
          "lastName",
          "dateOfBirth",
          "phone",
          "email",
          "pastNamesUsed",
          "streetAddress",
          "apartmentUnit",
          "city",
          "county",
          "state",
          "zipCode",
          "country",
          "jobTitle",
          "jobSlug",
          "applyingLocation",
          "locationId",
          "availableStartDate",
          "employmentInterest",
          "desiredHoursPerWeek",
          "desiredJobType",
          "dayShift",
          "nightShift",
          "closingShift",
          "previouslyEmployedHere",
          "previousEmploymentDates",
          "previouslyAppliedHere",
          "previousApplicationDate",
          "previousEmploymentHistory",
          "contactCurrentEmployer",
          "references",
          "firstJob",
          "heardAboutJob",
          "whyWorkHere",
          "felonyInPastSevenYears",
          "felonyDetails",
          "canPerformEssentialFunctions",
          "reliableTransportation",
          "canMeetAttendanceRequirements",
          "legalWorkAuthorization",
          "ageRange",
          "smsConsent",
          "emailLanguage",
          "gender",
          "ethnicity",
          "step2Completed",
          "step2CompletedAt",
          "declarationAccepted",
          "declarationAcceptedAt"
        ].includes(key))
        .sort((a, b) => a.localeCompare(b))
        .map((key) => ({ label: humanizeKey(key), value: formatValue(source[key]) }))
    }
  ];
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

async function loadApplicant() {
  const ok = await ensureSession();
  if (!ok) {
    return;
  }

  try {
    const { data } = await api.get(`/admin/applicants/${encodeURIComponent(route.params.id)}`);
    if (!statusOptions.includes(data.status)) {
      data.status = "New";
    }
    applicant.value = data;
    selectedStatus.value = data.status;
    const cards = getAppliedLocationCards(data);
    const savedSelection = String(data.selectedReviewLocationId || data.selectedReviewLocationKey || "").trim();
    const savedSelectionName = normalizeLocationKey(data.selectedReviewLocationName || "");
    const matchedLocation = cards.find((location) => {
      const normalizedName = normalizeLocationKey(location.name);
      return (
        location.key === savedSelection ||
        normalizeLocationKey(location.key) === savedSelection ||
        normalizedName === savedSelection ||
        normalizedName === savedSelectionName
      );
    });
    selectedReviewLocationKey.value = matchedLocation ? matchedLocation.key : cards[0]?.key || "";
    status.value = "";
  } catch (error) {
    status.value = "Could not load this applicant.";
  }
}

function goBack() {
  router.push({ name: "admin-applicants" });
}

function goToIdeas() {
  router.push({ name: "admin-ideas" });
}

async function saveApplicantStatus() {
  if (!applicant.value || !applicant.value.id) {
    return;
  }

  isSavingStatus.value = true;
  try {
    await api.patch(`/admin/applicants/${encodeURIComponent(applicant.value.id)}`, {
      status: selectedStatus.value
    });
    applicant.value.status = selectedStatus.value;
    status.value = "Status updated.";
  } catch (error) {
    status.value = "Could not update status.";
  } finally {
    isSavingStatus.value = false;
  }
}

async function saveSelectedLocation() {
  if (!applicant.value || !applicant.value.id) {
    return;
  }

  const selectedLocation = selectedReviewLocation.value;
  if (!selectedLocation) {
    status.value = "Choose a location first.";
    return;
  }

  isSavingSelectedLocation.value = true;

  try {
    const payload = {
      selectedReviewLocationId: selectedLocation.key,
      selectedReviewLocationName: selectedLocation.name
    };

    await api.patch(`/admin/applicants/${encodeURIComponent(applicant.value.id)}`, payload);
    await loadApplicant();
    status.value = `Saved review location: ${selectedLocation.name}.`;
  } catch (error) {
    status.value = "Could not save the selected location.";
  } finally {
    isSavingSelectedLocation.value = false;
  }
}

onMounted(loadApplicant);
</script>

<template>
  <section class="page-card">
    <div class="top-row">
      <h1>Applicant Detail</h1>
      <div class="top-actions">
        <button class="secondary-btn" @click="goToIdeas">Ideas</button>
        <button class="secondary-btn" @click="goBack">Back to List</button>
      </div>
    </div>

    <div v-if="applicant" class="contact-card">
      <div class="applicant-name">{{ fullName }}</div>
      <a v-if="applicant.phone" class="contact-phone" :href="`tel:${applicant.phone}`">{{ applicant.phone }}</a>
      <a
        v-if="applicant.email"
        class="email-btn"
        :href="`mailto:${applicant.email}`"
        role="button"
      >
        EMAIL
      </a>
    </div>

    <label for="detail-status">Status</label>
    <div class="top-actions">
      <select id="detail-status" v-model="selectedStatus">
        <option v-for="option in statusOptions" :key="option" :value="option">{{ option }}</option>
      </select>
      <button :disabled="isSavingStatus" @click="saveApplicantStatus">Save Status</button>
    </div>

    <p v-if="status" class="muted">{{ status }}</p>

    <div v-if="sections.length">
      <section v-for="section in sections" :key="section.title" class="detail-section">
        <h3>{{ section.title }}</h3>
        <div class="detail-grid">
          <div v-for="field in section.fields" :key="`${section.title}-${field.label}`" class="detail-row">
            <div class="detail-key">{{ field.label }}</div>
            <div class="detail-value">
              <template v-if="Array.isArray(field.value)">
                <ul class="location-list">
                  <li v-for="item in field.value" :key="item">{{ item }}</li>
                </ul>
              </template>
              <template v-else>
                {{ field.value }}
              </template>
            </div>
          </div>
        </div>
      </section>
    </div>
  </section>
</template>

<style scoped>
.contact-card {
  margin: 0.6rem 0 1.2rem;
  padding: 0.9rem 1.1rem;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  background: #fff5f5;
  display: grid;
  gap: 0.45rem;
}

.applicant-name {
  font-weight: 800;
  font-size: 1.3rem;
  color: #111827;
}

.contact-phone {
  font-weight: 700;
  color: #0f172a;
  font-size: 1.05rem;
  text-decoration: none;
}

.contact-phone:hover {
  text-decoration: underline;
}

.email-btn {
  display: inline-block;
  max-width: fit-content;
  padding: 0.55rem 1rem;
  border-radius: 8px;
  background: #ef4444;
  color: #ffffff;
  border: 1px solid #b91c1c;
  font-weight: 800;
  text-decoration: none;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.1);
  letter-spacing: 0.04em;
  text-transform: uppercase;
}

.email-btn:hover {
  background: #dc2626;
}

.detail-value {
  white-space: pre-line;
}

.location-list {
  margin: 0;
  padding-left: 1.2rem;
}

.location-review-section {
  margin-top: 1rem;
}

.location-review-grid {
  display: grid;
  gap: 0.85rem;
}

.location-review-card {
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  padding: 0.95rem 1rem;
  background: #f8fafc;
}

.location-review-header {
  display: flex;
  align-items: start;
  justify-content: space-between;
  gap: 1rem;
  margin-bottom: 0.65rem;
}

.location-review-name {
  font-weight: 800;
  font-size: 1.02rem;
  color: #0f172a;
}

.location-review-address {
  color: #64748b;
  font-size: 0.92rem;
  margin-top: 0.2rem;
}

.location-review-status {
  display: inline-flex;
  align-items: center;
  border-radius: 999px;
  padding: 0.25rem 0.65rem;
  font-size: 0.82rem;
  font-weight: 700;
  background: #e2e8f0;
  color: #0f172a;
  white-space: nowrap;
}

.location-review-status[data-status="Pending"] {
  background: #f1f5f9;
}

.location-review-status[data-status="Interviewing"] {
  background: #dbeafe;
  color: #1d4ed8;
}

.location-review-status[data-status="Offer"] {
  background: #fef3c7;
  color: #92400e;
}

.location-review-status[data-status="Hired"] {
  background: #dcfce7;
  color: #166534;
}

.location-review-status[data-status="Rejected"] {
  background: #fee2e2;
  color: #b91c1c;
}
</style>
