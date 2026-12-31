import { StrictMode } from "react";
import { createRoot } from "react-dom/client";

import { App } from "./App.js";
import { ReadingWorkspace } from "./ReadingWorkspace.js";
import "./styles.css";

const root = document.getElementById("root");
if (!root) throw new Error("reference console root is missing");

createRoot(root).render(
  <StrictMode>
    {window.location.pathname === "/reading" ? <ReadingWorkspace /> : <App />}
  </StrictMode>,
);
