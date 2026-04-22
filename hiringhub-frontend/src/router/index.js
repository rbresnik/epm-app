import { createRouter, createWebHistory } from "vue-router";
import AdminApplicantDetailView from "../views/AdminApplicantDetailView.vue";
import AdminApplicantsView from "../views/AdminApplicantsView.vue";
import AdminIdeasView from "../views/AdminIdeasView.vue";
import AdminLoginView from "../views/AdminLoginView.vue";

const routes = [
  { path: "/", redirect: "/admin/login" },
  { path: "/admin/login", name: "admin-login", component: AdminLoginView },
  { path: "/admin/applicants", name: "admin-applicants", component: AdminApplicantsView },
  { path: "/admin/ideas", name: "admin-ideas", component: AdminIdeasView },
  {
    path: "/admin/applicants/:id",
    name: "admin-applicant-detail",
    component: AdminApplicantDetailView
  }
];

const router = createRouter({
  history: createWebHistory(),
  routes
});

export default router;
