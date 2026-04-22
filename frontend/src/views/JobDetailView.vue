<script setup>
import { computed } from "vue";
import { useLanguage } from "../composables/language";
import { getStoreById } from "../data/locations";
import { useRoute } from "vue-router";
import { useRouter } from "vue-router";

const route = useRoute();
const router = useRouter();
const { t } = useLanguage();

const jobTitle = computed(() => String(route.query.job || t("Job Title", "Titulo del puesto")));
const location = computed(() => {
  const fromId = getStoreById(String(route.query.locationId || "").trim());
  if (fromId) {
    return fromId.displayName || fromId.name;
  }

  return String(route.query.location || t("Location", "Ubicacion"));
});

function goToApplication() {
  router.push({
    name: "application-step-1",
    query: {
      locationId: String(route.query.locationId || "").trim(),
      jobSlug: String(route.query.jobSlug || "").trim()
    }
  });
}
</script>

<template>
  <section class="page-card">
    <h2>{{ t("Job Detail", "Detalle del puesto") }}</h2>
    <p>{{ jobTitle }}</p>
    <p class="muted">{{ location }} | {{ t("Job ID", "ID del puesto") }} | {{ t("Pay Range", "Rango salarial") }} | {{ t("Employment Type", "Tipo de empleo") }}</p>
    <p>{{ t("Job Summary", "Resumen del puesto") }}</p>
    <p>{{ t("Responsibilities", "Responsabilidades") }}</p>
    <p>{{ t("Qualifications", "Calificaciones") }}</p>
    <p>{{ t("Benefits", "Beneficios") }}</p>
    <div class="actions">
      <button @click="goToApplication">{{ t("Apply Now", "Aplicar ahora") }}</button>
    </div>
  </section>
</template>
