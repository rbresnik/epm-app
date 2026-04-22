<script setup>
import { useRoute, useRouter } from "vue-router";
import ApplicationProgress from "../components/ApplicationProgress.vue";
import { useLanguage } from "../composables/language";

const route = useRoute();
const router = useRouter();
const { t } = useLanguage();

function goBack() {
  router.push({
    name: "application-step-2",
    query: route.query
  });
}

function goToNext() {
  router.push({
    name: "application-step-4",
    query: route.query
  });
}
</script>

<template>
  <section class="page-card">
    <ApplicationProgress :current-step="3" />
    <h2>{{ t("Application Step 3", "Solicitud Paso 3") }}</h2>
    <h3>{{ t("Dispute Resolution Agreement", "Acuerdo de resolución de disputas") }}</h3>
    <p><strong>El Pueblo Mexican Food</strong></p>
    <p>
      By submitting an application to El Pueblo Mexican Food, the applicant agrees that any dispute related to
      the application process, employment, or termination of employment will be resolved through binding
      arbitration rather than a lawsuit in court.
    </p>
    <p>
      Both the applicant and El Pueblo Mexican Food agree to first attempt to resolve any dispute through
      informal discussion. If the matter cannot be resolved, it will be submitted to a neutral arbitrator through
      a recognized arbitration service.
    </p>
    <p>
      The arbitrator may award any remedy available under applicable law. By agreeing to arbitration, the
      applicant understands they are waiving the right to have the dispute decided in court by a judge or jury,
      except where prohibited by law.
    </p>
    <p>This agreement takes effect when the application is submitted.</p>

    <div class="actions">
      <button @click="goToNext">{{ t("Continue", "Continuar") }}</button>
      <button @click="goBack" class="secondary-btn">{{ t("Back", "Regresar") }}</button>
    </div>
  </section>
</template>
