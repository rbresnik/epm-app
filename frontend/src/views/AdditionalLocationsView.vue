<script setup>
import { computed, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import { useLanguage } from "../composables/language";
import { getStoreById, storeLocations } from "../data/locations";

const route = useRoute();
const router = useRouter();
const { t } = useLanguage();

const selectedIds = ref([]);
const status = ref("");
const primaryLocationId = computed(() => String(route.query.locationId || "").trim());
const primaryStore = computed(() => getStoreById(primaryLocationId.value));
const otherStores = computed(() =>
  storeLocations.filter((store) => String(store.id) !== primaryLocationId.value)
);

function toggleStore(storeId) {
  const value = String(storeId);
  if (selectedIds.value.includes(value)) {
    selectedIds.value = selectedIds.value.filter((id) => id !== value);
    status.value = "";
    return;
  }

  if (selectedIds.value.length >= 3) {
    status.value = t("You may select up to 3 additional stores.", "Puedes seleccionar hasta 3 tiendas adicionales.");
    return;
  }

  selectedIds.value = [...selectedIds.value, value];
  status.value = "";
}

function continueToApplication() {
  router.push({
    name: "jobs-list",
    params: {
      locationId: primaryLocationId.value
    },
    query: {
      ...route.query,
      additionalLocationIds: selectedIds.value.join(",")
    }
  });
}

function goBack() {
  router.push({
    name: "location-results",
    query: {
      city: route.query.city,
      zip: route.query.zip
    }
  });
}
</script>

<template>
  <section class="page-card">
    <h2>{{ t("Additional Locations", "Ubicaciones adicionales") }}</h2>
    <p>
      {{
        t(
          "If you'd like to apply to additional nearby locations, you may select up to 3 stores.",
          "Si quieres aplicar a ubicaciones cercanas adicionales, puedes seleccionar hasta 3 tiendas."
        )
      }}
    </p>
    <p v-if="primaryStore" class="muted">
      {{ t("Primary location:", "Ubicacion principal:") }} {{ primaryStore.displayName || primaryStore.name }}
    </p>

    <div class="additional-location-list">
      <label
        v-for="store in otherStores"
        :key="store.id"
        class="additional-location-option"
      >
        <input
          type="checkbox"
          :checked="selectedIds.includes(String(store.id))"
          :disabled="!selectedIds.includes(String(store.id)) && selectedIds.length >= 3"
          @change="toggleStore(store.id)"
        />
        <span>
          <strong>{{ store.displayName || store.name }}</strong>
          <span>{{ store.address }}</span>
        </span>
      </label>
    </div>

    <p class="muted">{{ status }}</p>

    <div class="actions">
      <button @click="continueToApplication">{{ t("Continue", "Continuar") }}</button>
      <button class="secondary-btn" @click="goBack">{{ t("Back", "Regresar") }}</button>
    </div>
  </section>
</template>
