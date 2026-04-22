<script setup>
import { reactive } from "vue";
import { useLanguage } from "../composables/language";
import { useRouter } from "vue-router";

const form = reactive({
  firstName: "",
  lastName: "",
  email: "",
  password: ""
});
const router = useRouter();
const { t } = useLanguage();

function submitRegister() {
  router.push("/application/step-1");
}
</script>

<template>
  <section class="page-card">
    <h2>{{ t("Register", "Registro") }}</h2>
    <label for="first-name">{{ t("First Name", "Nombre") }}</label>
    <input id="first-name" v-model="form.firstName" />

    <label for="last-name">{{ t("Last Name", "Apellido") }}</label>
    <input id="last-name" v-model="form.lastName" />

    <label for="register-email">{{ t("Email", "Correo electronico") }}</label>
    <input id="register-email" v-model="form.email" type="email" />

    <label for="register-password">{{ t("Password", "Contrasena") }}</label>
    <input id="register-password" v-model="form.password" type="password" />

    <div class="actions">
      <button @click="submitRegister">{{ t("Create Account", "Crear cuenta") }}</button>
    </div>
  </section>
</template>
