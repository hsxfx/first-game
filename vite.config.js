import { cpSync, existsSync } from "node:fs";
import { resolve } from "node:path";
import { defineConfig } from "vite";

function copyGameData() {
  return {
    name: "copy-game-data",
    closeBundle() {
      const dist = resolve("dist");
      if (existsSync("data")) cpSync("data", resolve(dist, "data"), { recursive: true });
      if (existsSync("assets")) cpSync("assets", resolve(dist, "assets"), { recursive: true });
    },
  };
}

export default defineConfig({
  plugins: [copyGameData()],
  build: { assetsDir: "bundle" },
  server: { host: "127.0.0.1", port: 5173 },
  preview: { host: "127.0.0.1", port: 4173 },
});
