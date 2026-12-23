import path from "node:path";
import { fileURLToPath } from "node:url";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

const consoleRoot = path.dirname(fileURLToPath(import.meta.url));
const webRoot = path.join(consoleRoot, "src", "web");

export default defineConfig({
  root: webRoot,
  plugins: [react()],
  server: {
    host: "127.0.0.1",
    port: 5174,
  },
  preview: {
    host: "127.0.0.1",
    port: 4321,
  },
  build: {
    outDir: path.join(consoleRoot, "dist", "web"),
    emptyOutDir: true,
  },
});
