import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import path from "path";

export default defineConfig({
  plugins: [react()],
  build: {
    outDir: path.resolve(__dirname, "../tasks/static/tasks/dist"),
    emptyOutDir: true,
    rollupOptions: {
      input: path.resolve(__dirname, "src/login-entry.jsx"),
      output: {
        entryFileNames: "login.js",
        assetFileNames: "login.[ext]",
      },
    },
  },
});
