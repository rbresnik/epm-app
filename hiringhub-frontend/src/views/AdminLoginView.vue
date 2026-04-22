<script setup>
import { reactive, ref } from "vue";
import { useRouter } from "vue-router";
import api from "../services/api";

const router = useRouter();
const status = ref("");
const isLoading = ref(false);
const usernameInput = ref(null);
const passwordInput = ref(null);
const form = reactive({
  username: "",
  password: ""
});

async function submitLogin() {
  status.value = "";
  isLoading.value = true;

  try {
    const username = usernameInput.value?.value || form.username;
    const password = passwordInput.value?.value || form.password;
    const { data } = await api.post("/admin/login", {
      username,
      password
    });
    window.localStorage.setItem("hiringhubSessionToken", data.token || "");
    router.push({ name: "admin-applicants" });
  } catch (error) {
    status.value = "Login failed. Check username/password and try again.";
  } finally {
    isLoading.value = false;
  }
}
</script>

<template>
  <section class="page-card narrow-card">
    <h1>Hiring Hub</h1>
    <p class="muted">Admin access only</p>

    <form @submit.prevent="submitLogin">
      <label for="admin-username">Username</label>
      <input id="admin-username" ref="usernameInput" v-model="form.username" type="text" autocomplete="username" />

      <label for="admin-password">Password</label>
      <input
        id="admin-password"
        ref="passwordInput"
        v-model="form.password"
        type="password"
        autocomplete="current-password"
      />

      <div class="actions">
        <button type="submit" :disabled="isLoading">Sign In</button>
      </div>
    </form>

    <p class="muted">{{ status }}</p>
  </section>
</template>
