import React from "react";
import ReactDOM from "react-dom/client";
import App from "./App";
import "./index.css";
import { Command } from "@tauri-apps/plugin-shell";

// Launch backend sidecar on application start
const startBackend = async () => {
  try {
    const command = Command.sidecar("bin/taskflow-backend");
    const child = await command.spawn();
    console.log("Backend spawned with PID:", child.pid);
  } catch (err) {
    console.error("Failed to spawn backend:", err);
  }
};

startBackend();

ReactDOM.createRoot(document.getElementById("root") as HTMLElement).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
);
