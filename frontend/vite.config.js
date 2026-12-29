import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

// Tailwind CSS v4 is wired in through its first-party Vite plugin, so no
// postcss.config.js or tailwind.config.js is required.
export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    port: 5173,
    // The backend runs on :8000. CORS is enabled there, so requests can go
    // straight to the API origin (see src/api.js -> VITE_API_URL).
  },
});
