import { createRouter, createWebHistory } from "vue-router";
import ApplicationStep1View from "../views/ApplicationStep1View.vue";
import AdditionalLocationsView from "../views/AdditionalLocationsView.vue";
import ApplicationStep2View from "../views/ApplicationStep2View.vue";
import ApplicationStep3View from "../views/ApplicationStep3View.vue";
import ApplicationStep4View from "../views/ApplicationStep4View.vue";
import ApplicationStep5View from "../views/ApplicationStep5View.vue";
import JobDetailView from "../views/JobDetailView.vue";
import JobsListView from "../views/JobsListView.vue";
import JobPostingView from "../views/JobPostingView.vue";
import LandingView from "../views/LandingView.vue";
import LocationResultsView from "../views/LocationResultsView.vue";
import LocationSearchView from "../views/LocationSearchView.vue";
import LoginView from "../views/LoginView.vue";
import RegisterView from "../views/RegisterView.vue";
import RunbookView from "../views/RunbookView.vue";
import ProjectStatusView from "../views/ProjectStatusView.vue";

const routes = [
  { path: "/", name: "landing", component: LandingView },
  { path: "/location-search", name: "location-search", component: LocationSearchView },
  { path: "/location-results", name: "location-results", component: LocationResultsView },
  { path: "/jobs/:locationId", name: "jobs-list", component: JobsListView },
  { path: "/jobs/:locationId/:jobSlug", name: "job-posting", component: JobPostingView },
  { path: "/job-detail", name: "job-detail", component: JobDetailView },
  { path: "/application/additional-locations", name: "additional-locations", component: AdditionalLocationsView },
  { path: "/login", name: "login", component: LoginView },
  { path: "/register", name: "register", component: RegisterView },
  { path: "/application/step-1", name: "application-step-1", component: ApplicationStep1View },
  { path: "/application/step-2", name: "application-step-2", component: ApplicationStep2View },
  { path: "/application/step-3", name: "application-step-3", component: ApplicationStep3View },
  { path: "/application/step-4", name: "application-step-4", component: ApplicationStep4View },
  { path: "/application/step-5", name: "application-step-5", component: ApplicationStep5View },
  { path: "/runbook", name: "runbook", component: RunbookView },
  { path: "/project", name: "project-status", component: ProjectStatusView }
];

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior() {
    return { top: 0 };
  }
});

export default router;
