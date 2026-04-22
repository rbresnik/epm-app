<script setup>
import { reactive, ref } from "vue";
import { useLanguage } from "../composables/language";
import ApplicationProgress from "../components/ApplicationProgress.vue";
import api from "../services/api";
import { useRoute, useRouter } from "vue-router";

const route = useRoute();
const router = useRouter();

const form = reactive({
  gender: "",
  ethnicity: ""
});
const status = ref("");
const isSaving = ref(false);
const { t } = useLanguage();

function goBack() {
  router.push({
    name: "application-step-1",
    query: route.query
  });
}

async function goToNext() {
  if (!form.gender || !form.ethnicity) {
    status.value = t(
      "Please select both gender and ethnicity before continuing.",
      "Selecciona género y etnia antes de continuar."
    );
    return;
  }

  const applicantId = String(route.query.applicantId || "").trim();
  if (!applicantId) {
    status.value = t("Missing applicant ID. Please complete Step 1 again.", "Falta el ID del solicitante. Completa el Paso 1 nuevamente.");
    return;
  }

  isSaving.value = true;
  status.value = t("Saving Step 2...", "Guardando Paso 2...");
  try {
    await api.patch(`/applicants/${encodeURIComponent(applicantId)}`, {
      gender: form.gender,
      ethnicity: form.ethnicity
    });
  } catch (error) {
    status.value = t("Could not save Step 2 data. Please try again.", "No se pudo guardar la información del Paso 2. Inténtalo de nuevo.");
    isSaving.value = false;
    return;
  }

  router.push({
    name: "application-step-3",
    query: {
      ...route.query,
      gender: form.gender,
      ethnicity: form.ethnicity
    }
  });
  isSaving.value = false;
}
</script>

<template>
  <section class="page-card">
    <ApplicationProgress :current-step="2" />
    <h2>{{ t("Application Step 2", "Solicitud Paso 2") }}</h2>

    <h3>{{ t("Equal employment opportunity", "Igualdad de oportunidades de empleo") }}</h3>
    <p>
      {{ t("El Pueblo Mexican Food is committed to providing equal employment opportunities to all qualified applicants without regard to national origin, ancestry, citizenship, race, color, religious creed, gender, sexual orientation, military service, pregnancy, marital status, age (40 and over), physical disability, mental disability, medical condition, or any other characteristic protected by city, state or federal law. Various agencies of the government require employers to invite applicants to identify themselves as indicated below.", "El Pueblo Mexican Food está comprometido a brindar igualdad de oportunidades de empleo a todos los solicitantes calificados sin importar origen nacional, ascendencia, ciudadanía, raza, color, credo religioso, género, orientación sexual, servicio militar, embarazo, estado civil, edad (40 años o más), discapacidad física, discapacidad mental, condición médica o cualquier otra característica protegida por leyes municipales, estatales o federales. Varias agencias del gobierno requieren que los empleadores inviten a los solicitantes a identificarse como se indica a continuación.") }}
    </p>

    <p>
      <strong
        >{{ t("COMPLETION OF THIS FORM IS VOLUNTARY AND IN NO WAY AFFECTS THE DECISION REGARDING YOUR APPLICATION FOR EMPLOYMENT.", "COMPLETAR ESTE FORMULARIO ES VOLUNTARIO Y DE NINGUNA MANERA AFECTA LA DECISIÓN SOBRE TU SOLICITUD DE EMPLEO.") }}</strong
      >
    </p>

    <label for="app-step-2-gender">{{ t("INDICATE YOUR GENDER", "INDICA TU GÉNERO") }}</label>
    <select id="app-step-2-gender" v-model="form.gender" required>
      <option value="">{{ t("Select an option", "Selecciona una opción") }}</option>
      <option value="Female">{{ t("Female", "Femenino") }}</option>
      <option value="Male">{{ t("Male", "Masculino") }}</option>
      <option value="I do not wish to provide this information">{{ t("I do not wish to provide this information", "No deseo proporcionar esta información") }}</option>
    </select>

    <label for="app-step-2-ethnicity">{{ t("INDICATE YOUR ETHNICITY", "INDICA TU ETNIA") }}</label>
    <select id="app-step-2-ethnicity" v-model="form.ethnicity" required>
      <option value="">{{ t("Select an option", "Selecciona una opción") }}</option>
      <option value="Hispanic">{{ t("Hispanic", "Hispano") }}</option>
      <option value="White">{{ t("White", "Blanco") }}</option>
      <option value="Black">{{ t("Black", "Negro") }}</option>
      <option value="Pacific Islander">{{ t("Pacific Islander", "Isleño del Pacífico") }}</option>
      <option value="Asian">{{ t("Asian", "Asiático") }}</option>
      <option value="American Indian">{{ t("American Indian", "Indígena americano") }}</option>
      <option value="2 or more">{{ t("2 or more", "2 o más") }}</option>
      <option value="I do not wish to provide this information">{{ t("I do not wish to provide this information", "No deseo proporcionar esta información") }}</option>
    </select>

    <div class="actions">
      <button @click="goToNext" :disabled="isSaving">{{ t("Continue", "Continuar") }}</button>
      <button @click="goBack" class="secondary-btn">{{ t("Back", "Regresar") }}</button>
    </div>
    <p class="muted">{{ status }}</p>
  </section>
</template>
