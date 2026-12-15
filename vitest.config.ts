import path from "path";
import { fileURLToPath } from "url";
import react from "@vitejs/plugin-react";
import { configDefaults, defineConfig } from "vitest/config";

const __dirname = path.dirname(fileURLToPath(import.meta.url));

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./src"),
      // Next implements `server-only` in its compiler; outside Next it's a no-op here.
      "server-only": path.resolve(
        __dirname,
        "./node_modules/next/dist/compiled/server-only/empty.js"
      ),
    },
  },
  test: {
    environment: "jsdom",
    setupFiles: ["./vitest.setup.ts"],
    // tests/ holds node:test files (run with `node --test`), not Vitest suites.
    exclude: [...configDefaults.exclude, "tests/**"],
    globals: true,
    // Node 25+ ships its own localStorage global, which hides jsdom's and is
    // unusable without a storage file. Turn it off so tests get jsdom's.
    execArgv:
      Number(process.versions.node.split(".")[0]) >= 22 ? ["--no-experimental-webstorage"] : [],
  },
});
