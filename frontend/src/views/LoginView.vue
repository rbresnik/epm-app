<script setup>
import { reactive } from "vue";
import { useLanguage } from "../composables/language";
import { useRouter } from "vue-router";

const form = reactive({
  email: "",
  password: ""
});
const router = useRouter();
const { t } = useLanguage();

function submitLogin() {
  router.push("/application/step-1");
}

function goToRegister() {
  router.push("/register");
}
</script>

<template>
  <section class="page-card">
    <h2>{{ t("Login", "Iniciar sesion") }}</h2>
    <label for="login-email">{{ t("Email", "Correo electronico") }}</label>
    <input id="login-email" v-model="form.email" type="email" placeholder="name@example.com" />

    <label for="login-password">{{ t("Password", "Contrasena") }}</label>
    <input id="login-password" v-model="form.password" type="password" placeholder="********" />

    <div class="actions">
      <button @click="submitLogin">{{ t("Sign In", "Entrar") }}</button>
      <button @click="goToRegister">{{ t("Create Account", "Crear cuenta") }}</button>
    </div>
  </section>
</template>
