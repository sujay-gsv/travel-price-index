import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  // strictPort: fail loudly instead of moving to 5174, which the API's CORS list would block
  server: { port: 5173, strictPort: true },
});
