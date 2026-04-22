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

const canShowBarRoles = computed(() => {
  const id = Number(selectedLocationId.value);
  return id === 1 || id === 2;
});

const visibleJobs = computed(() =>
  jobs.filter((job) => {
    if ((job.id === "bartender" || job.id === "barback") && !canShowBarRoles.value) {
      return false;
    }
    return true;
  })
);

const jobs = [
  {
    id: "prep-cook",
    title: "Prep Cook",
    titleEs: "Cocinero de preparación",
    description: "Assist with food preparation and basic cooking tasks.",
    descriptionEs: "Ayuda con la preparación de alimentos y tareas básicas de cocina."
  },
  {
    id: "cook",
    title: "Cook",
    titleEs: "Cocinero",
    description:
      "Preparing and cooking El Pueblo's menu while keeping the line clean, stocked, and up to standard.",
    descriptionEs:
      "Prepara y cocina el menu de El Pueblo mientras mantiene la linea limpia, abastecida y en orden."
  },
  {
    id: "cashier",
    title: "Cashier",
    titleEs: "Cajero",
    description: "Processing payments, welcoming customers, providing exceptional service.",
    descriptionEs: "Procesa pagos, recibe clientes y brinda un servicio excepcional."
  },
  {
    id: "bartender",
    title: "Bartender",
    titleEs: "Bartender",
    description: "Mixing drinks, serving guests, creating enjoyable atmosphere.",
    descriptionEs: "Prepara bebidas, atiende invitados y crea un ambiente agradable.",
    note: "(Carmel Valley and Del Mar Only)",
    noteEs: "(Solo en Carmel Valley y Del Mar)"
  },
  {
    id: "dishwasher",
    title: "Dishwasher",
    titleEs: "Lavaplatos",
    description: "Cleaning dishes, maintaining kitchen hygiene, ensuring efficiency.",
    descriptionEs: "Lava utensilios, mantiene higiene en cocina y asegura eficiencia."
  },
  {
    id: "busser-food-runner",
    title: "Busser/Food Runner",
    titleEs: "Ayudante de piso/Runner",
    description: "Clearing tables, delivering food promptly, maintaining cleanliness.",
    descriptionEs: "Limpia mesas, entrega alimentos rápido y mantiene la limpieza."
  },
  {
    id: "barback",
    title: "Barback",
    titleEs: "Barback",
    description: "Maintaining the bar's cleanliness, restocking supplies, assisting bartenders.",
    descriptionEs: "Mantiene limpia la barra, repone suministros y apoya a bartenders."
  }
];

function goToDetails(job) {
  router.push({
    name: "job-posting",
    params: {
      locationId: selectedLocationId.value,
      jobSlug: job.id
    },
    query: route.query
  });
}
</script>

<template>
  <section class="page-card">
    <h2>{{ t("Open Positions", "Vacantes Abiertas") }}</h2>
    <p v-if="selectedLocations.length" class="muted">
      {{ t("Selected locations:", "Ubicaciones seleccionadas:") }} {{ selectedLocations.join(", ") }}
    </p>
    <p class="muted">{{ t("Choose a role to view details and continue your application.", "Elige un puesto para ver detalles y continuar tu solicitud.") }}</p>

    <div class="jobs-grid">
      <article v-for="job in visibleJobs" :key="job.id" class="job-card">
        <h3>{{ t(job.title, job.titleEs || job.title) }}</h3>
        <p v-if="job.note" class="job-note">{{ t(job.note, job.noteEs || job.note) }}</p>
        <p>{{ t(job.description, job.descriptionEs || job.description) }}</p>
        <div class="actions">
          <button @click="goToDetails(job)">{{ t("Learn More", "Más información") }}</button>
        </div>
      </article>
    </div>
  </section>
</template>
