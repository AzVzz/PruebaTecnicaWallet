import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    host: true,
    port: 5173,
    watch: {
      // Usa polling dentro de Docker (host Windows) para detectar cambios en archivos.
      usePolling: process.env.CHOKIDAR_USEPOLLING === "true",
    },
  },
});
