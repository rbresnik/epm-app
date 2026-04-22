<script setup>
import { computed } from "vue";
import { useLanguage } from "../composables/language";
import { getJobBySlug } from "../data/jobs";
import { getStoreById } from "../data/locations";
import { useRoute, useRouter } from "vue-router";

const route = useRoute();
const router = useRouter();
const { isSpanish, t } = useLanguage();

const selectedLocationId = computed(() => String(route.params.locationId || "").trim());
const jobSlug = computed(() => String(route.params.jobSlug || "").trim());

const selectedLocation = computed(() => {
  const fromId = getStoreById(selectedLocationId.value);
  if (fromId) {
    return fromId.displayName || fromId.name;
  }
  return t("All Locations", "Todas las ubicaciones");
});

const additionalLocationIds = computed(() =>
  String(route.query.additionalLocationIds || "")
    .split(",")
    .map((id) => id.trim())
    .filter(Boolean)
    .slice(0, 3)
);

const selectedLocations = computed(() => {
  const names = [];
  if (selectedLocation.value) {
    names.push(selectedLocation.value);
  }

  additionalLocationIds.value.forEach((id) => {
    const store = getStoreById(id);
    const name = store ? store.displayName || store.name : "";
    if (name && !names.includes(name)) {
      names.push(name);
    }
  });

  return names;
});

const job = computed(() => getJobBySlug(jobSlug.value));
const isRoleAvailableAtLocation = computed(() => {
  if (!job.value) {
    return false;
  }

  if (job.value.slug !== "bartender" && job.value.slug !== "barback") {
    return true;
  }

  const id = Number(selectedLocationId.value);
  return id === 1 || id === 2;
});

const metaItems = computed(() => {
  if (!job.value) {
    return [];
  }

  const types = isSpanish.value ? job.value.employmentTypesEs || job.value.employmentTypes : job.value.employmentTypes;
  return [...types, job.value.pay];
});

const localizedTitle = computed(() => {
  if (!job.value) {
    return "";
  }
  return isSpanish.value ? job.value.titleEs || job.value.title : job.value.title;
});

const localizedDescription = computed(() => {
  if (!job.value) {
    return "";
  }
  return isSpanish.value ? job.value.descriptionEs || job.value.description : job.value.description;
});

const localizedResponsibilities = computed(() => {
  if (!job.value) {
    return [];
  }
  return isSpanish.value ? job.value.responsibilitiesEs || job.value.responsibilities : job.value.responsibilities;
});

const localizedRequirements = computed(() => {
  if (!job.value) {
    return [];
  }
  return isSpanish.value ? job.value.requirementsEs || job.value.requirements : job.value.requirements;
});

function goToApply() {
  if (!job.value) {
    return;
  }

  router.push({
    name: "application-step-1",
    query: {
      ...route.query,
      locationId: selectedLocationId.value,
      jobSlug: job.value.slug
    }
  });
}

function goBackToJobs() {
  router.push({
    name: "jobs-list",
    params: {
      locationId: selectedLocationId.value
    },
    query: route.query
  });
}
</script>

<template>
  <section class="page-card">
    <template v-if="job && isRoleAvailableAtLocation">
      <h2>{{ localizedTitle }}</h2>
      <p class="muted">{{ t("Locations:", "Ubicaciones:") }} {{ selectedLocations.join(", ") }}</p>
      <p class="job-meta-line">
        <span v-for="item in metaItems" :key="item">{{ item }}</span>
      </p>

      <h3>{{ t("Job Overview", "Resumen del puesto") }}</h3>
      <p>{{ localizedDescription }}</p>

      <h3>{{ t("What You Will Do", "Lo que haras") }}</h3>
      <ul class="job-list">
        <li v-for="responsibility in localizedResponsibilities" :key="responsibility">
          {{ responsibility }}
        </li>
      </ul>

      <h3>{{ t("Requirements", "Requisitos") }}</h3>
      <ul class="job-list">
        <li v-for="requirement in localizedRequirements" :key="requirement">{{ requirement }}</li>
      </ul>

      <div class="actions">
        <button @click="goToApply">{{ t("Apply Now", "Aplicar ahora") }}</button>
        <button @click="goBackToJobs" class="secondary-btn">{{ t("Back to Jobs", "Volver a puestos") }}</button>
      </div>
    </template>

    <template v-else-if="job && !isRoleAvailableAtLocation">
      <h2>{{ localizedTitle }}</h2>
      <p class="muted">
        {{ t("This role is only available at El Pueblo Mexican Food - Del Mar and El Pueblo Mexican Food - Carmel Valley.", "Este puesto solo esta disponible en El Pueblo Mexican Food - Del Mar y El Pueblo Mexican Food - Carmel Valley.") }}
      </p>
      <div class="actions">
        <button @click="goBackToJobs">{{ t("Back to Jobs", "Volver a puestos") }}</button>
      </div>
    </template>

    <template v-else>
      <h2>{{ t("Job Not Found", "Puesto no encontrado") }}</h2>
      <p class="muted">{{ t("This job posting could not be found.", "No se encontro esta vacante.") }}</p>
      <div class="actions">
        <button @click="goBackToJobs">{{ t("Back to Jobs", "Volver a puestos") }}</button>
      </div>
    </template>
  </section>
</template>
