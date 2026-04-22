import { defineConfig, loadEnv } from "vite";
import vue from "@vitejs/plugin-vue";

function normalizeProxyTarget(env) {
  const explicitTarget = String(env.VITE_DEV_PROXY_TARGET || "").trim();
  if (explicitTarget) {
    return explicitTarget.replace(/\/api\/?$/, "");
  }

  const apiBaseUrl = String(env.VITE_API_BASE_URL || "").trim();
  if (apiBaseUrl) {
    return apiBaseUrl.replace(/\/api\/?$/, "");
  }

  return "https://ep-backend-199487469830.us-central1.run.app";
}

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), "");
  const proxyTarget = normalizeProxyTarget(env);

  return {
    plugins: [vue()],
    server: {
      port: 5173,
      proxy: {
        "/api": {
          target: proxyTarget,
          changeOrigin: true
        }
      }
    }
  };
});
