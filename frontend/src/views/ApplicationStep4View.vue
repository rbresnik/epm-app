<script setup>
import { ref } from "vue";
import { useLanguage } from "../composables/language";
import ApplicationProgress from "../components/ApplicationProgress.vue";
import api from "../services/api";
import { useRoute, useRouter } from "vue-router";

const route = useRoute();
const router = useRouter();
const certificationAccepted = ref(false);
const status = ref("");
const isSaving = ref(false);
const { t } = useLanguage();

function goBack() {
  router.push({
    name: "application-step-3",
    query: route.query
  });
}

async function goToNext() {
  if (!certificationAccepted.value) {
    status.value = t(
      "You must check the declaration box before continuing to Application Step 5.",
      "Debes marcar la casilla de declaracion antes de continuar al Paso 5."
    );
    return;
  }

  const applicantId = String(route.query.applicantId || "").trim();
  if (!applicantId) {
    status.value = t("Missing applicant ID. Please complete Step 1 again.", "Falta el ID del solicitante. Completa el Paso 1 nuevamente.");
    return;
  }

  isSaving.value = true;
  status.value = t("Saving Step 4...", "Guardando Paso 4...");

  try {
    const { data } = await api.patch(`/applicants/${encodeURIComponent(applicantId)}`, {
      declarationAccepted: true
    });

    const hasEmailFields =
      data && (Object.prototype.hasOwnProperty.call(data, "completionEmailSent") || Object.prototype.hasOwnProperty.call(data, "completionEmailAttempted"));

    if (hasEmailFields && !data?.completionEmailSent) {
      const fallback = t(
        "Application saved, but we could not send your confirmation email. Please click Continue again to retry.",
        "La solicitud se guardo, pero no pudimos enviar tu correo de confirmacion. Haz clic en Continuar nuevamente para reintentar."
      );
      status.value = data?.completionEmailError ? `${fallback} (${data.completionEmailError})` : fallback;
      isSaving.value = false;
      return;
    }
  } catch (error) {
    const backendMessage =
      error?.response?.data?.error || error?.response?.data?.detail || "";
    const statusCode = error?.response?.status;
    if (!error?.response) {
      status.value = t(
        "Could not save Step 4 declaration. Backend is not reachable.",
        "No se pudo guardar la declaracion del Paso 4. No se puede acceder al backend."
      );
    } else if (statusCode === 404) {
      status.value = t(
        "Could not save Step 4 declaration: applicant record was not found. Please restart from Step 1.",
        "No se pudo guardar la declaracion del Paso 4: no se encontro el registro del solicitante. Reinicia desde el Paso 1."
      );
    } else if (backendMessage) {
      status.value = t(
        `Could not save Step 4 declaration: ${backendMessage}`,
        `No se pudo guardar la declaracion del Paso 4: ${backendMessage}`
      );
    } else {
      status.value = t(
        "Could not save Step 4 declaration. Please try again.",
        "No se pudo guardar la declaracion del Paso 4. Intentalo de nuevo."
      );
    }
    isSaving.value = false;
    return;
  }

  router.push({
    name: "application-step-5",
    query: {
      ...route.query,
      confirmationEmailSent: "true"
    }
  });
  isSaving.value = false;
}
</script>

<template>
  <section class="page-card">
    <ApplicationProgress :current-step="4" />
    <h2>{{ t("Application Step 4", "Solicitud Paso 4") }}</h2>

    <h3>{{ t("At-Will and Certification Statement", "Declaracion de certificacion y empleo voluntario") }}</h3>
    <p><strong>{{ t("PLEASE READ CAREFULLY BEFORE COMPLETING YOUR APPLICATION!", "LEE CUIDADOSAMENTE ANTES DE COMPLETAR TU SOLICITUD.") }}</strong></p>

    <p>
      {{ t("I certify that the information given in this application is true and complete to the best of my knowledge and that I have not knowingly omitted any information that may impact the employment decision. I understand that the information may be verified by the Company, and I hereby authorize investigation of all statements contained in this application for employment, and I hereby release my present employer and past employers from all liability and damages whatsoever arising from the release of any and all information regarding my employment. If I am employed, in consideration of my employment, I agree to abide by all rules and policies of the Company, I also agree that the duration of my employment will not be for any specified term and may be terminated by me at will or at the will of the Company, with or without cause, and with or without notice, at any time. I understand that only the President of the Company has the authority to enter into an agreement for any specified period of time, or to make any agreement contrary to the foregoing, and then only if it is done in writing and signed by the President and by me.", "Certifico que la informacion proporcionada en esta solicitud es verdadera y completa segun mi leal saber y entender, y que no he omitido intencionalmente ninguna informacion que pueda afectar la decision de empleo. Entiendo que la informacion puede ser verificada por la Empresa, y autorizo la investigacion de todas las declaraciones contenidas en esta solicitud de empleo, y libero a mi empleador actual y a empleadores anteriores de toda responsabilidad y danos derivados de la divulgacion de cualquier informacion sobre mi empleo. Si soy contratado, acepto cumplir con todas las reglas y politicas de la Empresa. Tambien acepto que la duracion de mi empleo no sera por un periodo especifico y podra terminarse por mi o por la Empresa, con o sin causa y con o sin aviso, en cualquier momento. Entiendo que solo el Presidente de la Empresa tiene autoridad para celebrar un acuerdo por un periodo especifico o para hacer un acuerdo contrario a lo anterior, y unicamente si se hace por escrito y esta firmado por el Presidente y por mi.") }}
    </p>

    <p>
      {{ t("I understand that false or misleading information given in my application or interview(s) may result in my not being hired, or if hired, in my discharge from employment.", "Entiendo que la informacion falsa o enganosa en mi solicitud o entrevista(s) puede resultar en que no sea contratado, o en mi despido si ya fui contratado.") }}
    </p>

    <label for="app-step-4-certification"
      >{{ t("I DECLARE UNDER PENALTY OF PERJURY THAT ALL THE FOREGOING IS TRUE AND CORRECT.", "DECLARO BAJO PENA DE PERJURIO QUE TODO LO ANTERIOR ES VERDADERO Y CORRECTO.") }}</label
    >
    <label class="shift-option" for="app-step-4-certification">
      <input id="app-step-4-certification" v-model="certificationAccepted" type="checkbox" />
      <span>{{ t("I Agree", "Estoy de acuerdo") }}</span>
    </label>

    <div class="actions">
      <button @click="goToNext" :disabled="!certificationAccepted || isSaving">{{ t("Continue", "Continuar") }}</button>
      <button @click="goBack" class="secondary-btn">{{ t("Back", "Regresar") }}</button>
    </div>
    <p class="muted">{{ status }}</p>
  </section>
</template>
