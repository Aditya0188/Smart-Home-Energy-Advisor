/* ============================================================
   main.js — global UI behaviour
   Handles: dark/light theme toggle, navbar scroll effect
   ============================================================ */

(function () {
  "use strict";

  // ── Theme Toggle ──────────────────────────────────────────
  const root      = document.documentElement;
  const themeBtn  = document.getElementById("themeToggle");
  const themeIcon = document.getElementById("themeIcon");

  // Persist and restore theme preference
  const savedTheme = localStorage.getItem("ea-theme") || "dark";
  root.setAttribute("data-bs-theme", savedTheme);
  updateThemeIcon(savedTheme);

  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      const current = root.getAttribute("data-bs-theme");
      const next    = current === "dark" ? "light" : "dark";
      root.setAttribute("data-bs-theme", next);
      localStorage.setItem("ea-theme", next);
      updateThemeIcon(next);
    });
  }

  function updateThemeIcon(theme) {
    if (!themeIcon) return;
    themeIcon.className = theme === "dark"
      ? "bi bi-moon-stars-fill"
      : "bi bi-sun-fill text-warning";
  }

  // ── Navbar scroll shadow ──────────────────────────────────
  const nav = document.getElementById("mainNav");
  if (nav) {
    window.addEventListener("scroll", function () {
      nav.style.boxShadow = window.scrollY > 10
        ? "0 2px 16px rgba(0,0,0,.3)"
        : "none";
    }, { passive: true });
  }

  // ── Tooltip initialisation (Bootstrap) ───────────────────
  document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach(el => {
    new bootstrap.Tooltip(el);
  });

})();
