<script setup>
import { computed, reactive, ref } from "vue";
import { useLanguage } from "../composables/language";
import ApplicationProgress from "../components/ApplicationProgress.vue";
import { getJobBySlug } from "../data/jobs";
import { getStoreById } from "../data/locations";
import api from "../services/api";
import { useRoute, useRouter } from "vue-router";

const weekDays = [
  "Monday",
  "Tuesday",
  "Wednesday",
  "Thursday",
  "Friday",
  "Saturday",
  "Sunday",
  "Not available for this shift"
];
const notAvailableShift = "Not available for this shift";

const form = reactive({
  firstName: "",
  lastName: "",
  dateOfBirth: "",
  email: "",
  streetAddress: "",
  apartmentUnit: "",
  city: "",
  state: "",
  county: "",
  zipCode: "",
  country: "United States",
  phone: "",
  previouslyEmployedHere: "",
  previousEmploymentDates: "",
  previouslyAppliedHere: "",
  previousApplicationDate: "",
  smsConsent: "",
  emailLanguage: "",
  dayShift: [],
  nightShift: [],
  closingShift: [],
  heardAboutJob: "",
  whyWorkHere: "",
  desiredHoursPerWeek: "",
  desiredJobType: "",
  availableStartDate: "",
  employmentInterest: "",
  previousEmploymentHistory: "",
  contactCurrentEmployer: "",
  references: "",
  felonyInPastSevenYears: "",
  felonyDetails: "",
  canPerformEssentialFunctions: "",
  reliableTransportation: "",
  canMeetAttendanceRequirements: "",
  firstJob: "",
  legalWorkAuthorization: "",
  ageRange: "",
  currentLocation: "",
  applyingLocation: "",
  additionalLocationIds: "",
  additionalApplicationLocations: [],
  jobTitle: "",
  locationId: "",
  jobSlug: ""
});

const status = ref("");
const route = useRoute();
const router = useRouter();
const { isSpanish, t, language } = useLanguage();
const dayLabels = {
  Monday: "Lunes",
  Tuesday: "Martes",
  Wednesday: "Miércoles",
  Thursday: "Jueves",
  Friday: "Viernes",
  Saturday: "Sábado",
  Sunday: "Domingo",
  "Not available for this shift": "No disponible para este turno"
};

const selectedLocationId = computed(() => String(route.query.locationId || "").trim());
const selectedJobSlug = computed(() => String(route.query.jobSlug || "").trim());

const applyingLocation = computed(() => {
  const store = getStoreById(selectedLocationId.value);
  if (store) {
    return store.displayName || store.name;
  }
  return "";
});

const additionalLocationIds = computed(() =>
  String(route.query.additionalLocationIds || "")
    .split(",")
    .map((id) => id.trim())
    .filter(Boolean)
    .slice(0, 3)
);

const additionalApplicationLocations = computed(() =>
  additionalLocationIds.value
    .map((id) => getStoreById(id))
    .filter(Boolean)
    .map((store) => ({
      id: String(store.id),
      name: store.displayName || store.name,
      address: store.address,
      notificationEmail: "rob@elpueblomex.com"
    }))
);

const applicationLocationNames = computed(() => {
  const names = [];
  if (applyingLocation.value) {
    names.push(applyingLocation.value);
  }
  additionalApplicationLocations.value.forEach((store) => {
    if (store.name && !names.includes(store.name)) {
      names.push(store.name);
    }
  });
  return names;
});

const selectedJobTitle = computed(() => {
  const job = getJobBySlug(selectedJobSlug.value);
  if (job) {
    return job.title;
  }
  return "";
});

const whyWorkHereCount = computed(() => form.whyWorkHere.length);
const dayLabel = (day) => (isSpanish.value ? dayLabels[day] || day : day);

form.applyingLocation = applyingLocation.value;
form.additionalLocationIds = additionalLocationIds.value.join(",");
form.additionalApplicationLocations = additionalApplicationLocations.value;
form.jobTitle = selectedJobTitle.value;
form.locationId = selectedLocationId.value;
form.jobSlug = selectedJobSlug.value;
form.emailLanguage = language.value === "es" ? "Spanish" : "English";

function toggleShift(shiftKey, day) {
  const items = form[shiftKey];
  if (items.includes(day)) {
    form[shiftKey] = items.filter((entry) => entry !== day);
    return;
  }

  if (day === notAvailableShift) {
    form[shiftKey] = [notAvailableShift];
    return;
  }

  if (items.includes(notAvailableShift)) {
    form[shiftKey] = [day];
    return;
  }

  form[shiftKey] = [...items, day];
}

function isShiftDayDisabled(shiftKey, day) {
  return day !== notAvailableShift && form[shiftKey].includes(notAvailableShift);
}

function formatMonthYear(event) {
  const digits = event.target.value.replace(/\D/g, "").slice(0, 4);
  form.previousApplicationDate = digits.length >= 2 ? `${digits.slice(0, 2)}/${digits.slice(2)}` : digits;
}

function autofillWithTestData() {
  form.firstName = "Test";
  form.lastName = "Applicant";
  form.dateOfBirth = "1997-05-14";
  form.email = "test.applicant@example.com";
  form.streetAddress = "123 Testing Ave";
  form.apartmentUnit = "Unit 4";
  form.city = "San Diego";
  form.state = "California";
  form.county = "San Diego";
  form.zipCode = "92101";
  form.country = "United States";
  form.phone = "(201) 555-0123";
  form.previouslyEmployedHere = "No";
  form.previousEmploymentDates = "";
  form.previouslyAppliedHere = "No";
  form.previousApplicationDate = "";
  form.smsConsent = "Yes";
  form.emailLanguage = "English";
  form.dayShift = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"];
  form.nightShift = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"];
  form.closingShift = ["Not available for this shift"];
  form.heardAboutJob = "Indeed";
  form.whyWorkHere = "I enjoy fast-paced teamwork and providing great customer service.";
  form.desiredHoursPerWeek = "33-40";
  form.desiredJobType = "Full Time";
  form.availableStartDate = "2026-03-02";
  form.employmentInterest = "Full Time";
  form.previousEmploymentHistory =
    "1) Test Grill, Cook, 2022-2024. 2) Sample Cafe, Cashier, 2020-2022. 3) Demo Diner, Busser, 2018-2020.";
  form.contactCurrentEmployer = "No";
  form.references =
    "Maria Lopez - Former Manager - (619) 555-0101; John Kim - Coworker - (619) 555-0102; Ana Ruiz - Supervisor - (619) 555-0103";
  form.felonyInPastSevenYears = "No";
  form.felonyDetails = "";
  form.canPerformEssentialFunctions = "Yes";
  form.reliableTransportation = "Yes";
  form.canMeetAttendanceRequirements = "Yes";
  form.firstJob = "No";
  form.legalWorkAuthorization = "Yes";
  form.ageRange = "Yes";
  status.value = t("Step 1 autofilled with test data.", "Paso 1 completado automáticamente con datos de prueba.");
}

async function submitApplication() {
  status.value = t("Submitting...", "Enviando...");
  try {
    const payload = {
      ...form,
      applyingLocation: applyingLocation.value || form.applyingLocation,
      additionalLocationIds: additionalLocationIds.value.join(","),
      additionalApplicationLocations: additionalApplicationLocations.value,
      jobTitle: selectedJobTitle.value || form.jobTitle,
      locationId: selectedLocationId.value || form.locationId,
      jobSlug: selectedJobSlug.value || form.jobSlug
    };

    const { data } = await api.post("/applicants", payload);
    status.value = t(`Application submitted. Applicant ID: ${data.id}`, `Solicitud enviada. ID del solicitante: ${data.id}`);
    router.push({
      name: "application-step-2",
      query: {
        applicantId: String(data.id || ""),
        applicantEmail: form.email,
        locationId: selectedLocationId.value || form.locationId,
        additionalLocationIds: additionalLocationIds.value.join(","),
        jobSlug: selectedJobSlug.value || form.jobSlug,
        applyingLocation: applyingLocation.value || form.applyingLocation,
        jobTitle: selectedJobTitle.value || form.jobTitle
      }
    });
  } catch (error) {
    const responseData = error?.response?.data;
    const backendMessage =
      (typeof responseData === "string" ? responseData : "") ||
      responseData?.error ||
      responseData?.detail ||
      "";
    const statusCode = error?.response?.status;
    const isNetworkError = !error?.response;
    if (isNetworkError) {
      status.value = t(
        "Submission failed. Backend is not reachable at /api. Make sure the backend server is running.",
        "El envio fallo. No se puede acceder al backend en /api. Asegurate de que el servidor backend este en ejecucion."
      );
    } else if (statusCode === 503) {
      status.value = t(
        `Submission failed: backend storage unavailable (HTTP ${statusCode}).`,
        `El envio fallo: almacenamiento del backend no disponible (HTTP ${statusCode}).`
      );
    } else if (backendMessage) {
      status.value = t(
        `Submission failed (HTTP ${statusCode}): ${backendMessage}`,
        `El envio fallo (HTTP ${statusCode}): ${backendMessage}`
      );
    } else {
      status.value = t(
        `Submission failed (HTTP ${statusCode}).`,
        `El envio fallo (HTTP ${statusCode}).`
      );
    }
  }
}

function goBack() {
  if (window.history.length > 1) {
    router.back();
    return;
  }
  router.push("/location-search");
}
</script>

<template>
  <section class="page-card">
    <ApplicationProgress :current-step="1" />
    <h2>{{ t("Application Step 1", "Solicitud Paso 1") }}</h2>
    <p class="muted">{{ t("All Fields Are Required", "Todos los campos son obligatorios") }}</p>
    <button type="button" class="secondary-btn" @click="autofillWithTestData">
      {{ t("Autofill for Testing Purposes", "Autollenar para pruebas") }}
    </button>
    <p v-if="applicationLocationNames.length" class="muted">
      {{ t("Applying locations:", "Ubicaciones de solicitud:") }}
      {{ applicationLocationNames.join(", ") }}
    </p>
    <p v-if="selectedJobTitle" class="muted">{{ t("Role applied for:", "Puesto solicitado:") }} {{ selectedJobTitle }}</p>

    <h3>{{ t("Personal Information", "Informacion personal") }}</h3>

    <label for="app-first-name">{{ t("First Name", "Nombre") }}</label>
    <input id="app-first-name" v-model="form.firstName" required />

    <label for="app-last-name">{{ t("Last Name", "Apellido") }}</label>
    <input id="app-last-name" v-model="form.lastName" required />

    <label for="app-date-of-birth">{{ t("Date of Birth", "Fecha de nacimiento") }}</label>
    <input id="app-date-of-birth" v-model="form.dateOfBirth" type="date" required />

    <label for="app-email">{{ t("Email", "Correo electronico") }}</label>
    <input id="app-email" v-model="form.email" type="email" required />
    <p class="muted">
      {{ t("If you don't have an email address, create one here:", "Si no tienes correo electronico, crea uno aqui:") }}
      <a
        href="https://accounts.google.com/signup"
        target="_blank"
        rel="noopener noreferrer"
        class="email-help-link"
      >
        {{ t("Create a Gmail account", "Crear una cuenta de Gmail") }}</a
      >.
    </p>

    <label for="app-street-address">{{ t("Street address", "Direccion") }}</label>
    <input id="app-street-address" v-model="form.streetAddress" required />

    <label for="app-apartment-unit">{{ t("Apartment/Unit Number", "Numero de departamento/unidad") }}</label>
    <input id="app-apartment-unit" v-model="form.apartmentUnit" />

    <label for="app-city">{{ t("City", "Ciudad") }}</label>
    <input id="app-city" v-model="form.city" required />

    <label for="app-state">{{ t("State", "Estado") }}</label>
    <select id="app-state" v-model="form.state" required>
      <option value="">{{ t("Select an option", "Selecciona una opcion") }}</option>
      <option value="California">{{ t("California", "California") }}</option>
      <option value="Arizona">{{ t("Arizona", "Arizona") }}</option>
      <option value="Nevada">{{ t("Nevada", "Nevada") }}</option>
      <option value="Texas">{{ t("Texas", "Texas") }}</option>
      <option value="Other">{{ t("Other", "Otro") }}</option>
    </select>

    <label for="app-county">{{ t("County", "Condado") }}</label>
    <input id="app-county" v-model="form.county" required />

    <label for="app-zip-code">{{ t("Zip Code", "Codigo postal") }}</label>
    <input
      id="app-zip-code"
      v-model="form.zipCode"
      inputmode="numeric"
      pattern="\\d{5}"
      maxlength="5"
      required
    />
    <p class="muted">{{ t("Zip Code must be (5) digits.", "El codigo postal debe tener (5) digitos.") }}</p>

    <label for="app-country">{{ t("Country", "Pais") }}</label>
    <select id="app-country" v-model="form.country">
      <option value="United States">{{ t("United States", "Estados Unidos") }}</option>
    </select>

    <label for="app-phone">{{ t("Phone Number", "Numero de telefono") }}</label>
    <input id="app-phone" v-model="form.phone" required />

    <label for="app-previously-employed-here">{{ t("Have you ever been employed by our Company?", "Has trabajado antes para nuestra empresa?") }}</label>
    <select id="app-previously-employed-here" v-model="form.previouslyEmployedHere" required>
      <option value="">{{ t("Select an option", "Selecciona una opcion") }}</option>
      <option value="Yes">{{ t("Yes", "Si") }}</option>
      <option value="No">{{ t("No", "No") }}</option>
    </select>

    <label for="app-previous-employment-dates">{{ t("If yes, list the dates you were employed", "Si respondiste si, indica las fechas de empleo") }}</label>
    <input id="app-previous-employment-dates" v-model="form.previousEmploymentDates" />

    <label for="app-previously-applied-here"
      >{{ t("Have you ever applied for employment at our Company?", "Has aplicado antes para empleo en nuestra empresa?") }}</label
    >
    <select id="app-previously-applied-here" v-model="form.previouslyAppliedHere" required>
      <option value="">{{ t("Select an option", "Selecciona una opcion") }}</option>
      <option value="Yes">{{ t("Yes", "Si") }}</option>
      <option value="No">{{ t("No", "No") }}</option>
    </select>

    <label for="app-previous-application-date">{{ t("If yes, date you applied", "Si respondiste si, fecha en que aplicaste") }}</label>
    <input
      id="app-previous-application-date"
      v-model="form.previousApplicationDate"
      inputmode="numeric"
      maxlength="5"
      placeholder="MM/YY"
      @input="formatMonthYear"
    />

    <label for="app-sms-consent"
      >{{ t("Do you agree to receive text messages at the phone number provided?", "Aceptas recibir mensajes de texto al numero proporcionado?") }}</label
    >
    <select id="app-sms-consent" v-model="form.smsConsent" required>
      <option value="">{{ t("Select an option", "Selecciona una opcion") }}</option>
      <option value="Yes">{{ t("Yes", "Si") }}</option>
      <option value="No">{{ t("No", "No") }}</option>
    </select>
    <p class="muted">
      {{ t("Opt-in to receive job updates via text messages from El Pueblo Mexican Food. Message and data rates may apply. Message frequency may vary. Reply HELP for help or STOP to cancel. View El Pueblo Mexican Food's Privacy Policy and Terms & Conditions.", "Acepta recibir actualizaciones de empleo por mensaje de texto de El Pueblo Mexican Food. Pueden aplicar cargos de mensaje y datos. La frecuencia puede variar. Responde HELP para ayuda o STOP para cancelar. Consulta la Politica de Privacidad y Terminos y Condiciones de El Pueblo Mexican Food.") }}
    </p>

    <label for="app-email-language">{{ t("EMAIL LANGUAGE", "IDIOMA DEL CORREO") }}</label>
    <select id="app-email-language" v-model="form.emailLanguage" required>
      <option value="">{{ t("Select an option", "Selecciona una opcion") }}</option>
      <option value="English">{{ t("English", "Ingles") }}</option>
      <option value="Spanish">{{ t("Spanish", "Espanol") }}</option>
    </select>

    <h3>{{ t("PLEASE SELECT THE DAYS AND SHIFTS YOU ARE AVAILABLE TO WORK", "SELECCIONA LOS DIAS Y TURNOS EN LOS QUE PUEDES TRABAJAR") }}</h3>

    <label>{{ t("OPENING / MORNING (5:30am-3pm)", "APERTURA / MANANA (5:30am-3pm)") }}</label>
    <div class="shift-grid">
      <label
        v-for="day in weekDays"
        :key="`day-${day}`"
        class="shift-option"
        :class="{ disabled: isShiftDayDisabled('dayShift', day) }"
      >
        <input
          type="checkbox"
          :checked="form.dayShift.includes(day)"
          :disabled="isShiftDayDisabled('dayShift', day)"
          @change="toggleShift('dayShift', day)"
        />
        <span>{{ dayLabel(day) }}</span>
      </label>
    </div>

    <label>{{ t("DAY (1pm-7pm)", "DIA (1pm-7pm)") }}</label>
    <div class="shift-grid">
      <label
        v-for="day in weekDays"
        :key="`night-${day}`"
        class="shift-option"
        :class="{ disabled: isShiftDayDisabled('nightShift', day) }"
      >
        <input
          type="checkbox"
          :checked="form.nightShift.includes(day)"
          :disabled="isShiftDayDisabled('nightShift', day)"
          @change="toggleShift('nightShift', day)"
        />
        <span>{{ dayLabel(day) }}</span>
      </label>
    </div>

    <label>{{ t("CLOSING / NIGHT (4pm-1am)", "CIERRE / NOCHE (4pm-1am)") }}</label>
    <div class="shift-grid">
      <label
        v-for="day in weekDays"
        :key="`closing-${day}`"
        class="shift-option"
        :class="{ disabled: isShiftDayDisabled('closingShift', day) }"
      >
        <input
          type="checkbox"
          :checked="form.closingShift.includes(day)"
          :disabled="isShiftDayDisabled('closingShift', day)"
          @change="toggleShift('closingShift', day)"
        />
        <span>{{ dayLabel(day) }}</span>
      </label>
    </div>

    <h3>{{ t("ADDITIONAL INFORMATION", "INFORMACION ADICIONAL") }}</h3>

    <h3>{{ t("Employment Desired", "Empleo deseado") }}</h3>

    <label for="app-available-start-date">{{ t("Date available to start", "Fecha disponible para iniciar") }}</label>
    <input id="app-available-start-date" v-model="form.availableStartDate" type="date" required />

    <label for="app-employment-interest">{{ t("Are you interested in:", "Estas interesado en:") }}</label>
    <select id="app-employment-interest" v-model="form.employmentInterest" required>
      <option value="">{{ t("Select an option", "Selecciona una opcion") }}</option>
      <option value="Temporary">{{ t("Temporary", "Temporal") }}</option>
      <option value="Full Time">{{ t("Full Time", "Tiempo completo") }}</option>
      <option value="Part Time">{{ t("Part Time", "Medio tiempo") }}</option>
    </select>

    <label for="app-heard-about-job">{{ t("How did you hear about this Job?", "Como te enteraste de este trabajo?") }}</label>
    <select id="app-heard-about-job" v-model="form.heardAboutJob" required>
      <option value="">{{ t("Select an option", "Selecciona una opcion") }}</option>
      <option value="Indeed">Indeed</option>
      <option value="Google Search">{{ t("Google Search", "Busqueda de Google") }}</option>
      <option value="Social Media">{{ t("Social Media", "Redes sociales") }}</option>
      <option value="Friend/Family Referral">{{ t("Friend/Family Referral", "Recomendacion de amigo/familia") }}</option>
      <option value="Walk-In">{{ t("Walk-In", "Visita en persona") }}</option>
      <option value="Other">{{ t("Other", "Otro") }}</option>
    </select>

    <label for="app-why-work-here">{{ t("Tell us why you want to work at El Pueblo Mexican Food.", "Dinos por que quieres trabajar en El Pueblo Mexican Food.") }}</label>
    <textarea
      id="app-why-work-here"
      v-model="form.whyWorkHere"
      maxlength="250"
      rows="4"
      class="text-area"
      required
    ></textarea>
    <p class="muted">{{ t("Character limit is 250", "El limite de caracteres es 250") }} ({{ whyWorkHereCount }}/250)</p>

    <label for="app-hours-per-week">{{ t("How many hours a week would you like to work?", "Cuantas horas a la semana te gustaria trabajar?") }}</label>
    <select id="app-hours-per-week" v-model="form.desiredHoursPerWeek" required>
      <option value="">{{ t("Select an option", "Selecciona una opcion") }}</option>
      <option>4-12</option>
      <option>13-21</option>
      <option>22-29</option>
      <option>30-40+</option>
    </select>

    <label for="app-job-type">{{ t("What type of job are you looking for?", "Que tipo de empleo buscas?") }}</label>
    <select id="app-job-type" v-model="form.desiredJobType" required>
      <option value="">{{ t("Select an option", "Selecciona una opcion") }}</option>
      <option value="Part Time">{{ t("Part Time", "Medio tiempo") }}</option>
      <option value="Full Time">{{ t("Full Time", "Tiempo completo") }}</option>
      <option value="Either">{{ t("Either", "Cualquiera") }}</option>
    </select>

    <label for="app-first-job">{{ t("Is this your first job?", "Este es tu primer trabajo?") }}</label>
    <select id="app-first-job" v-model="form.firstJob" required>
      <option value="">{{ t("Select an option", "Selecciona una opcion") }}</option>
      <option value="Yes">{{ t("Yes", "Si") }}</option>
      <option value="No">{{ t("No", "No") }}</option>
    </select>

    <h3>{{ t("Experience", "Experiencia") }}</h3>
    <p class="muted">
      {{ t("List the last three (3) employers, starting with the most recent and go back 10 years including military service.", "Enumera los ultimos tres (3) empleadores, comenzando por el mas reciente y retrocediendo 10 anos, incluyendo servicio militar.") }}
    </p>
    <label for="app-previous-employment-history"
      >{{ t("Use the space below to type information about your previous employment", "Usa el espacio de abajo para escribir informacion de tu empleo anterior") }}</label
    >
    <textarea
      id="app-previous-employment-history"
      v-model="form.previousEmploymentHistory"
      rows="5"
      class="text-area"
    ></textarea>

    <label for="app-contact-current-employer"
      >{{ t("May we contact your current or most recent employer?", "Podemos contactar a tu empleador actual o mas reciente?") }}</label
    >
    <select id="app-contact-current-employer" v-model="form.contactCurrentEmployer" required>
      <option value="">{{ t("Select an option", "Selecciona una opcion") }}</option>
      <option value="Yes">{{ t("Yes", "Si") }}</option>
      <option value="No">{{ t("No", "No") }}</option>
    </select>

    <h3>{{ t("References", "Referencias") }}</h3>
    <label for="app-references"
      >{{ t("Use the space below to enter 3 references. Include name, relationship and phone number", "Usa el espacio de abajo para ingresar 3 referencias. Incluye nombre, relacion y numero de telefono") }}</label
    >
    <textarea id="app-references" v-model="form.references" rows="4" class="text-area"></textarea>

    <label for="app-felony-in-past-seven-years"
      >{{ t("Within the past 7 years, have you been convicted of or pled guilty to a felony crime? (Do not list convictions that have been expunged, sealed or for marijuana-related offenses in the past two years)", "En los ultimos 7 anos, has sido condenado o te has declarado culpable de un delito grave? (No incluyas condenas eliminadas, selladas o por ofensas relacionadas con marihuana en los ultimos dos anos)") }}</label
    >
    <select id="app-felony-in-past-seven-years" v-model="form.felonyInPastSevenYears" required>
      <option value="">{{ t("Select an option", "Selecciona una opcion") }}</option>
      <option value="Yes">{{ t("Yes", "Si") }}</option>
      <option value="No">{{ t("No", "No") }}</option>
    </select>

    <label for="app-felony-details"
      >{{ t("If yes, state the nature of the crime(s), when convicted and the dispositions of the case. A conviction will not necessarily disqualify from employment. The nature of the offense, the surrounding circumstances and the relevance of the offense to the position applied for may be considered.", "Si respondiste si, describe la naturaleza del delito, cuando fue la condena y la resolucion del caso. Una condena no necesariamente descalifica para empleo. Se puede considerar la naturaleza de la ofensa, las circunstancias y la relevancia para el puesto solicitado.") }}</label
    >
    <textarea id="app-felony-details" v-model="form.felonyDetails" rows="4" class="text-area"></textarea>

    <label for="app-essential-functions"
      >{{ t("Can you perform the essential job functions of this job, with or without accommodation?", "Puedes realizar las funciones esenciales de este trabajo, con o sin adaptacion?") }}</label
    >
    <select id="app-essential-functions" v-model="form.canPerformEssentialFunctions" required>
      <option value="">{{ t("Select an option", "Selecciona una opcion") }}</option>
      <option value="Yes">{{ t("Yes", "Si") }}</option>
      <option value="No">{{ t("No", "No") }}</option>
    </select>

    <label for="app-reliable-transportation">{{ t("Do you have reliable transportation?", "Tienes transporte confiable?") }}</label>
    <select id="app-reliable-transportation" v-model="form.reliableTransportation" required>
      <option value="">{{ t("Select an option", "Selecciona una opcion") }}</option>
      <option value="Yes">{{ t("Yes", "Si") }}</option>
      <option value="No">{{ t("No", "No") }}</option>
    </select>

    <label for="app-attendance-requirements"
      >{{ t("Can you meet the attendance requirements of this job?", "Puedes cumplir con los requisitos de asistencia de este trabajo?") }}</label
    >
    <select id="app-attendance-requirements" v-model="form.canMeetAttendanceRequirements" required>
      <option value="">{{ t("Select an option", "Selecciona una opcion") }}</option>
      <option value="Yes">{{ t("Yes", "Si") }}</option>
      <option value="No">{{ t("No", "No") }}</option>
    </select>

    <label for="app-legal-work"
      >{{ t("Can you provide legal documentation establishing your eligibility to work in the United States?", "Puedes proporcionar documentacion legal que demuestre tu elegibilidad para trabajar en Estados Unidos?") }}</label
    >
    <select id="app-legal-work" v-model="form.legalWorkAuthorization" required>
      <option value="">{{ t("Select an option", "Selecciona una opcion") }}</option>
      <option value="Yes">{{ t("Yes", "Si") }}</option>
      <option value="No">{{ t("No", "No") }}</option>
    </select>

    <label for="app-age-range">{{ t("Are you 16-17, 18-20, or 21+?", "Tienes 16-17, 18-20, o 21+?") }}</label>
    <select id="app-age-range" v-model="form.ageRange" required>
      <option value="">{{ t("Select an option", "Selecciona una opcion") }}</option>
      <option value="Yes">{{ t("Yes", "Si") }}</option>
      <option value="No">{{ t("No", "No") }}</option>
    </select>

    <div class="actions">
      <button @click="submitApplication">{{ t("Continue", "Continuar") }}</button>
      <button @click="goBack">{{ t("BACK", "REGRESAR") }}</button>
    </div>
    <p class="muted">{{ status }}</p>
  </section>
</template>

