<script setup>
import { computed } from "vue";
import { useLanguage } from "../composables/language";
import { getStoreById } from "../data/locations";
import { useRoute, useRouter } from "vue-router";

const route = useRoute();
const router = useRouter();
const { t } = useLanguage();

const selectedLocationId = computed(() => String(route.params.locationId || "").trim());
const selectedLocation = computed(() => {
  const fromId = getStoreById(selectedLocationId.value);
  if (fromId) {
    return fromId.displayName || fromId.name;
  }

  return "";
});

function goToApply() {
  router.push({
    name: "login",
    query: {
      locationId: selectedLocationId.value,
      location: selectedLocation.value,
      job: t("Prep Cook", "Cocinero de preparacion")
    }
  });
}

function goBackToJobs() {
  router.push({
    name: "jobs-list",
    params: {
      locationId: selectedLocationId.value
    }
  });
}
</script>

<template>
  <section class="page-card">
    <h2>{{ t("Prep Cook", "Cocinero de preparacion") }}</h2>
    <p class="muted">{{ t("Location:", "Ubicacion:") }} {{ selectedLocation || t("All Locations", "Todas las ubicaciones") }}</p>
    <p class="job-meta-line">
      <span>{{ t("Full Time", "Tiempo completo") }}</span>
      <span>$24/hr ($18/hr base + average $6/hr tips)</span>
    </p>

    <h3>{{ t("Job Overview", "Resumen del puesto") }}</h3>
    <p>
      {{ t("We are a fast paced Mexican restaurant looking for responsible and reliable Prep Cook.", "Somos un restaurante mexicano de ritmo rapido buscando un cocinero de preparacion responsable y confiable.") }}
    </p>

    <h3>{{ t("What You Will Do", "Lo que haras") }}</h3>
    <ul class="job-list">
      <li>{{ t("Wash and chop fresh vegetables for salsa.", "Lava y pica vegetales frescos para salsa.") }}</li>
      <li>{{ t("Prepare and marinate meats for tacos.", "Prepara y marina carnes para tacos.") }}</li>
      <li>{{ t("Make guacamole and ensure it is fresh and flavorful.", "Prepara guacamole asegurando frescura y sabor.") }}</li>
      <li>{{ t("Prepare and cook rice and beans.", "Prepara y cocina arroz y frijoles.") }}</li>
      <li>{{ t("Grate cheese and ensure an adequate supply.", "Ralla queso y mantiene suministro suficiente.") }}</li>
      <li>{{ t("Prepare and slice limes for garnish.", "Prepara y corta limones para guarnicion.") }}</li>
      <li>{{ t("Make fresh batches of pico de gallo.", "Prepara lotes frescos de pico de gallo.") }}</li>
      <li>{{ t("Prepare and fry tortilla chips.", "Prepara y frie totopos.") }}</li>
      <li>{{ t("Ensure a stock of fresh tortillas.", "Asegura inventario de tortillas frescas.") }}</li>
      <li>{{ t("Organize and restock necessary ingredients for the next shift.", "Organiza y repone ingredientes necesarios para el siguiente turno.") }}</li>
    </ul>

    <h3>{{ t("Requirements", "Requisitos") }}</h3>
    <ul class="job-list">
      <li>{{ t("Food Handlers Certificate.", "Certificado de manipulacion de alimentos.") }}</li>
    </ul>

    <div class="actions">
      <button @click="goToApply">{{ t("Apply Now", "Aplicar ahora") }}</button>
      <button @click="goBackToJobs" class="secondary-btn">{{ t("Back to Jobs", "Volver a puestos") }}</button>
    </div>
  </section>
</template>
