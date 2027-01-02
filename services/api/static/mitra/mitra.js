/* Progressive enhancement untuk halaman mitra NOURBIE (dialog konfirmasi & toggle harga naik). */

(() => {
  const dialog = document.getElementById("confirm-dialog");
  const titleEl = document.getElementById("dialog-title");
  const descEl = document.getElementById("dialog-description");
  const cancelBtn = document.getElementById("dialog-cancel");
  const confirmBtn = document.getElementById("dialog-confirm");
  let pendingForm = null;

  document.querySelectorAll("[data-price-panel]").forEach((panel) => {
    panel.hidden = true;
  });

  document.addEventListener("click", (event) => {
    const toggle = event.target.closest("[data-toggle-price]");
    if (!toggle) {
      return;
    }
    const targetId = toggle.getAttribute("data-toggle-price");
    const panel = targetId ? document.getElementById(targetId) : null;
    if (!panel) {
      return;
    }
    const willOpen = panel.hidden;
    panel.hidden = !willOpen;
    toggle.classList.toggle("is-selected", willOpen);
    toggle.setAttribute("aria-expanded", String(willOpen));
    if (willOpen) {
      const input = panel.querySelector("input[name='harga_baru_rp']");
      if (input) {
        input.focus();
      }
    }
  });

  if (!dialog || typeof dialog.showModal !== "function") {
    return;
  }

  document.addEventListener("submit", (event) => {
    const form = event.target;
    if (!(form instanceof HTMLFormElement)) {
      return;
    }
    const confirmTitle = form.dataset.confirmTitle;
    if (!confirmTitle || form.dataset.confirmed === "1") {
      return;
    }
    event.preventDefault();
    pendingForm = form;
    if (titleEl) {
      titleEl.textContent = confirmTitle;
    }
    if (descEl) {
      descEl.textContent = form.dataset.confirmDesc || "";
    }
    if (confirmBtn) {
      confirmBtn.textContent = form.dataset.confirmLabel || "Lanjut";
    }
    dialog.showModal();
    if (cancelBtn) {
      cancelBtn.focus();
    }
  });

  if (cancelBtn) {
    cancelBtn.addEventListener("click", () => {
      pendingForm = null;
      dialog.close();
    });
  }

  if (confirmBtn) {
    confirmBtn.addEventListener("click", () => {
      const form = pendingForm;
      pendingForm = null;
      dialog.close();
      if (form) {
        form.dataset.confirmed = "1";
        form.submit();
      }
    });
  }
})();
