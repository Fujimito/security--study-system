import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      // 開発時は API を同一オリジンに見せる
      "/api": "http://127.0.0.1:8000",
    },
  },
});
