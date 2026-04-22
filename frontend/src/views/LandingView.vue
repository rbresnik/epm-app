<script setup>
import { useRouter } from "vue-router";
import { useLanguage } from "../composables/language";

const router = useRouter();
const { t } = useLanguage();

function goToNextStep() {
  router.push("/location-search");
}
</script>

<template>
  <section class="page-card">
    <h2>{{ t("El Pueblo Mexican Food is hiring!", "El Pueblo Mexican Food esta contratando.") }}</h2>
    <p>{{ t("Start your application and find openings at nearby locations.", "Comienza tu solicitud y encuentra vacantes en ubicaciones cercanas.") }}</p>
    <p>{{ t("You will see a list of open positions during the application process!", "Veras una lista de vacantes durante el proceso de solicitud.") }}</p>
    <p><strong>{{ t("Benefits Include:", "Los beneficios incluyen:") }}</strong></p>
    <ul>
      <li>{{ t("Healthcare-Medical, Dental, and Vision", "Seguro medico, dental y de vision") }}</li>
      <li>{{ t("Paid Vacation", "Vacaciones pagadas") }}</li>
      <li>{{ t("Paid Sick Leave", "Dias de enfermedad pagados") }}</li>
      <li>{{ t("Free Meal every Shift", "Comida gratis en cada turno") }}</li>
      <li>401K</li>
    </ul>
    <h3>{{ t("Application for Employment", "Solicitud de Empleo") }}</h3>
    <p>
      {{ t("We are pleased that you are seeking employment with El Pueblo Mexican Food. Applicants are considered without regard to race, color, religion, sex, age or national origin, or any factors prohibited by local, state, or federal laws. We are proud to be an Equal Opportunity Employer.", "Nos complace que estes buscando empleo con El Pueblo Mexican Food. Los solicitantes son considerados sin importar raza, color, religion, sexo, edad u origen nacional, ni cualquier otro factor prohibido por leyes locales, estatales o federales. Estamos orgullosos de ser un empleador que ofrece igualdad de oportunidades.") }}
    </p>
    <div class="actions">
      <button @click="goToNextStep">{{ t("Apply Now", "Aplicar Ahora") }}</button>
    </div>
  </section>
</template>
