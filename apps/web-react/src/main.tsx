import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import "./styles/tokens.css";
import "./styles/app.css";
import App from "./App.tsx";
import { lang } from "./lib/i18n";

// screen readers, hyphenation and CSS upper-casing (i / İ) follow it
document.documentElement.lang = lang;

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <App />
  </StrictMode>
);

// the service worker makes the app installable and opens it offline from the home screen (public/sw.js);
// production builds only, so the dev server's hot reload is never served from a cache
if (import.meta.env.PROD && "serviceWorker" in navigator) {
  window.addEventListener("load", () => {
    navigator.serviceWorker.register("/sw.js").catch(() => {
      // not installable then, the site itself keeps working
    });
  });
}
