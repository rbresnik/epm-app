<script setup>
import { computed } from "vue";
import { useLanguage } from "../composables/language";

const props = defineProps({
  currentStep: {
    type: Number,
    required: true
  },
  totalSteps: {
    type: Number,
    default: 5
  }
});

const { t } = useLanguage();

const safeCurrent = computed(() => Math.min(Math.max(props.currentStep, 1), props.totalSteps));
const progressPercent = computed(() => ((safeCurrent.value - 1) / (props.totalSteps - 1 || 1)) * 100);
const steps = computed(() =>
  Array.from({ length: props.totalSteps }, (_, index) => {
    const step = index + 1;
    return {
      step,
      active: step <= safeCurrent.value
    };
  })
);
</script>

<template>
  <div class="application-progress" role="progressbar" :aria-valuenow="safeCurrent" aria-valuemin="1" :aria-valuemax="totalSteps">
    <div class="application-progress-header">
      <span>{{ t("Application Progress", "Progreso de la solicitud") }}</span>
      <span>{{ t(`Step ${safeCurrent} of ${totalSteps}`, `Paso ${safeCurrent} de ${totalSteps}`) }}</span>
    </div>

    <div class="application-progress-track">
      <div class="application-progress-fill" :style="{ width: `${progressPercent}%` }"></div>
      <div class="application-progress-steps">
        <div v-for="entry in steps" :key="entry.step" class="application-progress-step" :class="{ active: entry.active }">
          {{ entry.step }}
        </div>
      </div>
    </div>
  </div>
</template>
