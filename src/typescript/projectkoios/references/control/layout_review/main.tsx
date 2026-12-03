import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import "@annotorious/react/annotorious-react.css";
import "katex/dist/katex.min.css";
import { LayoutReviewApp } from "./components/LayoutReviewApp";
import "./style.css";

const root = document.getElementById("root");
if (!root) throw new Error("Layout review root is unavailable.");
createRoot(root).render(
  <StrictMode>
    <LayoutReviewApp />
  </StrictMode>,
);
