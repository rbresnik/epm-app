<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";
import { useLanguage } from "../composables/language";

const city = ref("");
const zip = ref("");
const router = useRouter();
const { t } = useLanguage();

function goToResults() {
  router.push({
    path: "/location-results",
    query: {
      city: city.value.trim(),
      zip: zip.value.trim()
    }
  });
}
</script>

<template>
  <section class="page-card">
    <h2>{{ t("Search Opportunities Near You", "Busca oportunidades cerca de ti") }}</h2>
    <form class="location-entry-form" @submit.prevent="goToResults">
      <input v-model="city" :placeholder="t('City', 'Ciudad')" />
      <input v-model="zip" :placeholder="t('ZIP Code', 'Código postal')" />
      <button type="submit">{{ t("Search", "Buscar") }}</button>
    </form>
    <p class="muted">{{ t("Enter your city and ZIP to view location results.", "Ingresa tu ciudad y código postal para ver resultados de ubicaciones.") }}</p>
    <div class="actions">
      <button @click="router.push('/')">{{ t("Back", "Regresar") }}</button>
    </div>
  </section>
</template>
