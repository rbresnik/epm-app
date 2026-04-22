<script setup>
import { computed } from "vue";
import ApplicationProgress from "../components/ApplicationProgress.vue";
import { useLanguage } from "../composables/language";
import { getJobBySlug } from "../data/jobs";
import { getStoreById } from "../data/locations";
import { useRoute, useRouter } from "vue-router";

const route = useRoute();
const router = useRouter();
const { t } = useLanguage();
const applicantEmail = computed(() => String(route.query.applicantEmail || "").trim());
const emailConfirmationSent = computed(() => String(route.query.confirmationEmailSent || "") === "true");

const positionAppliedFor = computed(() => {
  const queryTitle = String(route.query.jobTitle || "").trim();
  if (queryTitle) {
    return queryTitle;
  }

  const slug = String(route.query.jobSlug || "").trim();
  const job = getJobBySlug(slug);
  return job ? job.title : t("the selected position", "la posición seleccionada");
});

const locationAppliedFor = computed(() => {
  const queryLocation = String(route.query.applyingLocation || "").trim();
  const locationId = String(route.query.locationId || "").trim();
  const store = getStoreById(locationId);
  const primaryLocation = queryLocation || (store ? store.displayName || store.name : "");
  const names = [];
  if (primaryLocation) {
    names.push(primaryLocation);
  }

  String(route.query.additionalLocationIds || "")
    .split(",")
    .map((id) => id.trim())
    .filter(Boolean)
    .slice(0, 3)
    .forEach((id) => {
      const additionalStore = getStoreById(id);
      const name = additionalStore ? additionalStore.displayName || additionalStore.name : "";
      if (name && !names.includes(name)) {
        names.push(name);
      }
    });

  return names.length ? names.join(", ") : t("the selected location", "la ubicación seleccionada");
});

function goHome() {
  router.push({ name: "landing" });
}
</script>

<template>
  <section class="page-card">
    <ApplicationProgress :current-step="5" />
    <h2>{{ t("Application Step 5", "Solicitud Paso 5") }}</h2>
    <h3>{{ t(" Thank you for your interest!", "Gracias por tu interés.") }}</h3>
    <p>{{ t("You have successfully applied for:", "Has aplicado exitosamente para:") }}</p>
    <p>{{ positionAppliedFor }} {{ t("at", "en") }} {{ locationAppliedFor }}</p>
    <p v-if="emailConfirmationSent && applicantEmail">
      {{ t("A confirmation email has been sent to", "Se envio un correo de confirmacion a") }}: <strong>{{ applicantEmail }}</strong>
    </p>
    <p>{{ t("Please check your email for updates regarding the status of your application.", "Revisa tu correo para recibir actualizaciones sobre el estado de tu solicitud.") }}</p>

    <div class="actions">
      <button @click="goHome">{{ t("Return Home", "Volver al inicio") }}</button>
    </div>
  </section>
</template>
