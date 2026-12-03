import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";
import { fileURLToPath, URL } from "node:url";

export default defineConfig({
  base: "/",
  plugins: [react()],
  build: {
    outDir: fileURLToPath(
      new URL(
        "../../../../../python/projectkoios/references/control/layout_review/static/",
        import.meta.url,
      ),
    ),
    emptyOutDir: true,
    sourcemap: false,
    rollupOptions: {
      output: {
        entryFileNames: "app.js",
        chunkFileNames: "chunk-[hash].js",
        assetFileNames: (assetInfo) =>
          assetInfo.names.some((name) => name.endsWith(".css"))
            ? "style.css"
            : "asset-[hash][extname]",
      },
    },
  },
});
