/**
 * NOURBIE — M-01 Halaman Mitra
 *
 * FRONTEND PREVIEW ONLY.
 *
 * Seluruh data merupakan data contoh.
 * Tidak terhubung ke API, database,
 * token produksi, atau aplikasi mobile.
 */

const app = document.getElementById("app");

const dialog = document.getElementById(
  "confirm-dialog"
);

const dialogTitle = document.getElementById(
  "dialog-title"
);

const dialogDescription = document.getElementById(
  "dialog-description"
);

const dialogConfirm = document.getElementById(
  "dialog-confirm"
);

const dialogCancel = document.getElementById(
  "dialog-cancel"
);

const params = new URLSearchParams(
  window.location.search
);

/* ========================================
   Preview state
   ======================================== */

const availablePreviews = [
  "merchant",
  "answered",
  "officer",
  "referral",
  "expired",
  "conflict",
];

const requestedPreview =
  params.get("preview") || "merchant";

const state = {
  screen: availablePreviews.includes(
    requestedPreview
  )
    ? requestedPreview
    : "expired",

  merchantStatus: "answered",
  referralStatus: "opened",

  error: "",
};

/* ========================================
   Dummy order data
   ======================================== */

const order = {
  code: "NB–7K2M",
  pickupDate: "Kam 24 Des",
  deadline: "16.05",

  items: [
    {
      id: 1,
      name: "Bayam 1 ikat",
      image: "bayam.svg",
      price: 3000,
      status: "SANGGUP",
      newPrice: "",
    },
    {
      id: 2,
      name: "Wortel 250 g",
      image: "wortel.svg",
      price: 4000,
      status: "SANGGUP",
      newPrice: "",
    },
    {
      id: 3,
      name: "Labu kuning 500 g",
      image: "labu.svg",
      price: 6000,
      status: "HABIS",
      newPrice: "",
    },
  ],
};

const orderOptions = [
  {
    label: "Ada",
    value: "SANGGUP",
  },
  {
    label: "Habis",
    value: "HABIS",
  },
  {
    label: "Harga naik",
    value: "HARGA_NAIK",
  },
];

/* ========================================
   Helpers
   ======================================== */

function formatRupiah(value) {
  return (
    "Rp" +
    new Intl.NumberFormat("id-ID").format(value)
  );
}

function setTheme(theme) {
  document.body.dataset.theme = theme;
}

function changeScreen(screen) {
  state.screen = screen;
  state.error = "";

  render();

  window.scrollTo(0, 0);

  app.querySelector("h1")?.focus();
}

function pageTitle(text, description = "") {
  return `
    <header class="page-header">
      <h1 tabindex="-1">${text}</h1>
      ${
        description
          ? `<p class="page-subtitle">
               ${description}
             </p>`
          : ""
      }
    </header>
  `;
}

function primaryButton(label, action) {
  return `
    <footer class="page-footer">
      <button
        type="button"
        class="button button-primary"
        data-action="${action}"
      >
        ${label}
      </button>
    </footer>
  `;
}

/* ========================================
   Confirmation dialog
   ======================================== */

let pendingAction = null;

function showConfirmation({
  title,
  description,
  confirmLabel,
  onConfirm,
}) {
  dialogTitle.textContent = title;
  dialogDescription.textContent = description;

  dialogConfirm.textContent = confirmLabel;

  pendingAction = onConfirm;

  dialog.showModal();

  dialogCancel.focus();
}

dialogCancel.addEventListener("click", () => {
  dialog.close();
});

dialog.addEventListener("close", () => {
  pendingAction = null;
});

dialogConfirm.addEventListener("click", () => {
  const action = pendingAction;

  pendingAction = null;

  dialog.close();

  if (action) {
    action();
  }
});

/* ========================================
   Merchant — Order item
   ======================================== */

function renderOrderItem(item) {
  const options = orderOptions
    .map((option) => {
      const selected =
        item.status === option.value;

      return `
        <button
          type="button"
          class="option-button
            ${selected ? "is-selected" : ""}"
          aria-pressed="${selected}"
          data-action="select-option"
          data-item="${item.id}"
          data-option="${option.value}"
        >
          ${
            selected
              ? `<span
                   class="check-mark"
                   aria-hidden="true"
                 >✓</span>`
              : ""
          }

          ${option.label}
        </button>
      `;
    })
    .join("");

  return `
    <article class="order-card">

      <div class="product-row">

        <img
          class="product-image"
          src="./assets/${item.image}"
          alt=""
        >

        <h3 class="product-name">
          ${item.name}
        </h3>

        <span class="product-price">
          ${formatRupiah(item.price)}
        </span>

      </div>

      <div
        class="option-group"
        role="group"
        aria-label="Ketersediaan ${item.name}"
      >
        ${options}
      </div>

      ${
        item.status === "HARGA_NAIK"
          ? `
            <div class="price-field">

              <label for="price-${item.id}">
                Harga baru per kemasan
              </label>

              <div class="price-input-wrapper">
                <span>Rp</span>

                <input
                  id="price-${item.id}"
                  class="price-input"
                  type="text"
                  inputmode="numeric"
                  pattern="[0-9]*"
                  placeholder="Masukkan harga"
                  data-price-item="${item.id}"
                  value="${item.newPrice}"
                >
              </div>

            </div>
          `
          : ""
      }

    </article>
  `;
}

/* ========================================
   M-01 — Merchant
   ======================================== */

function renderMerchant() {
  setTheme("merchant");

  app.innerHTML = `
    <img
      class="shop-topper"
      src="./assets/atap-warung.svg"
      alt=""
    >

    ${pageTitle(
      `Pesanan ${order.code}<br>(simulasi)`,
      `Ambil ${order.pickupDate}.
       Jawab sebelum ${order.deadline}`
    )}

    <section class="content">
      <div class="order-list">

        ${order.items.map(renderOrderItem).join("")}

        <p
          id="order-error"
          class="error-message"
          role="alert"
        >
          ${state.error}
        </p>

      </div>
    </section>

    ${primaryButton(
      "Kirim jawaban",
      "submit-order"
    )}
  `;
}

/* ========================================
   M-01 — After merchant answers
   ======================================== */

function renderAnswered() {
  setTheme("merchant");

  const status = state.merchantStatus;

  let heading = "Terima kasih";

  let description =
    `Siapkan untuk ${order.pickupDate}.`;

  let actionLabel = "Siap diambil";
  let action = "order-ready";

  if (status === "ready") {
    heading = "Siap diambil";

    description =
      `Kode pesanan ${order.code}.`;

    actionLabel = "Sudah diambil";
    action = "order-collected";
  }

  if (status === "collected") {
    heading = "Sudah diambil";
    description = "Pesanan selesai.";

    actionLabel = "";
    action = "";
  }

  if (status === "unavailable") {
    description =
      "Tidak ada bahan yang disanggupi.";

    actionLabel = "";
    action = "";
  }

  app.innerHTML = `
    <img
      class="shop-topper"
      src="./assets/atap-warung.svg"
      alt=""
    >

    ${pageTitle(
      `Pesanan ${order.code}<br>(simulasi)`
    )}

    <section class="center-content">

      <div class="thank-you-circle">

        <img
          class="thank-you-mascot"
          src="./assets/terima-kasih.svg"
          alt=""
        >

        <span class="speech-bubble">
          Makasih!
        </span>

      </div>

      <h1 tabindex="-1">
        ${heading}
      </h1>

      <p>${description}</p>

    </section>

    ${
      actionLabel
        ? primaryButton(actionLabel, action)
        : ""
    }
  `;
}

/* ========================================
   M-01 — Officer, closed referral
   ======================================== */

function renderOfficer() {
  setTheme("officer");

  app.innerHTML = `
    <header class="page-header">

      <h1 tabindex="-1">
        Rujukan RJ–3F9Q<br>
        (simulasi)
      </h1>

      <p class="page-description">
        Berisi data kesehatan anak.
        Buka bila Anda petugasnya.
      </p>

    </header>

    <section class="envelope-content">

      <img
        class="envelope-image"
        src="./assets/surat-tertutup.svg"
        alt="Amplop rujukan tertutup"
      >

    </section>

    ${primaryButton(
      "Buka",
      "open-referral"
    )}
  `;
}

/* ========================================
   M-01 — Referral details
   ======================================== */

function renderReferral() {
  setTheme("officer");

  /*
   * Data fiktif dari desain Figma.
   * Data pasien asli tidak boleh
   * ditanam dalam JavaScript produksi.
   */

  const status = state.referralStatus;

  let actionLabel = "Tindak lanjuti";
  let action = "follow-up";

  if (status === "followed-up") {
    actionLabel = "Selesai";
    action = "finish-referral";
  }

  if (status === "finished") {
    actionLabel = "";
    action = "";
  }

  app.innerHTML = `
    <header class="page-header referral-header">

      <h1 tabindex="-1">
        Rujukan RJ–3F9Q (simulasi)
      </h1>

      <p class="page-subtitle">
        Naya, perempuan, 10 bulan
      </p>

    </header>

    <section class="content referral-content">

      <article class="referral-card">

        <div class="referral-status">

          <img
            src="./assets/kuning.svg"
            alt="Status kuning"
          >

          <h3>
            Berat perlu dicek minggu ini
          </h3>

        </div>

        <div
          class="weight-summary"
          aria-label="Naik 80 gram dalam 30 hari.
          KBM 300 gram."
        >

          <div
            class="weight-arc"
            aria-hidden="true"
          >

            <img
              class="weight-arc-image"
              src="./assets/busur-kenaikan-berat.svg"
              alt=""
            >

            <div class="weight-number">
              80 g
            </div>

          </div>

          <p class="weight-caption">
            30 hari, KBM 300 g
          </p>

        </div>

        <dl class="referral-data">

          <dt>Berat</dt>
          <dd>
            7,60 kg (23 Nov),<br>
            7,68 kg (23 Des)
          </dd>

          <dt>Panjang</dt>
          <dd>70,0 cm (23 Des)</dd>

          <dt>Status KMS</dt>
          <dd>T</dd>

          <dt>Tanda bahaya</dt>
          <dd>6 ditanya, tidak ada</dd>

          <dt>Kecepatan</dt>
          <dd>WHO p15 ke atas</dd>

        </dl>

        ${
          status === "followed-up"
            ? `<p role="status">
                 Rujukan ditindaklanjuti.
               </p>`
            : ""
        }

        ${
          status === "finished"
            ? `<h3 role="status">
                 Rujukan selesai
               </h3>`
            : ""
        }

      </article>

    </section>

    ${
      actionLabel
        ? primaryButton(actionLabel, action)
        : ""
    }
  `;
}

/* ========================================
   M-01 — Expired link
   ======================================== */

function renderExpired() {
  setTheme("expired");

  app.innerHTML = `
    <section class="center-content expired-content">

      <img
        class="expired-image"
        src="./assets/tautan-terputus.svg"
        alt=""
      >

      <h1 tabindex="-1">
        Tautan ini sudah tidak berlaku
      </h1>

      <p>
        Hubungi pengasuh atau Puskesmas.
      </p>

    </section>
  `;
}

/* ========================================
   Conflict preview
   ======================================== */

function renderConflict() {
  setTheme("expired");

  app.innerHTML = `
    <section class="center-content">

      <h1 tabindex="-1">
        Halaman ini sudah berubah.
      </h1>

      <p>Muat ulang</p>

    </section>

    ${primaryButton(
      "Muat ulang",
      "reload"
    )}
  `;
}

/* ========================================
   Order validation
   ======================================== */

function validateOrder() {
  for (const item of order.items) {
    if (item.status !== "HARGA_NAIK") {
      continue;
    }

    const price = Number(item.newPrice);

    if (
      !item.newPrice ||
      !Number.isSafeInteger(price) ||
      price <= item.price
    ) {
      const error = document.getElementById(
        "order-error"
      );

      state.error =
        `Masukkan harga baru ${item.name} ` +
        `yang lebih tinggi dari ` +
        `${formatRupiah(item.price)}.`;

      error.textContent = state.error;

      document
        .getElementById(`price-${item.id}`)
        ?.focus();

      return false;
    }
  }

  return true;
}

/* ========================================
   Action handlers
   ======================================== */

function selectOption(button) {
  const id = Number(button.dataset.item);

  const option = button.dataset.option;

  const item = order.items.find(
    (product) => product.id === id
  );

  const validOption = orderOptions.some(
    (entry) => entry.value === option
  );

  if (!item || !validOption) {
    return;
  }

  item.status = option;

  if (option !== "HARGA_NAIK") {
    item.newPrice = "";
  }

  state.error = "";

  renderMerchant();

  if (option === "HARGA_NAIK") {
    document
      .getElementById(`price-${id}`)
      ?.focus();
  } else {
    app.querySelector(
      `[data-item="${id}"]` +
      `[data-option="${option}"]`
    )?.focus();
  }
}

function submitOrder() {
  if (!validateOrder()) {
    return;
  }

  showConfirmation({
    title: "Kirim jawaban?",

    description:
      "Periksa kembali ketersediaan " +
      "dan harga bahan.",

    confirmLabel: "Kirim jawaban",

    onConfirm: () => {
      const hasAvailableItems =
        order.items.some(
          (item) => item.status === "SANGGUP"
        );

      state.merchantStatus =
        hasAvailableItems
          ? "answered"
          : "unavailable";

      changeScreen("answered");
    },
  });
}

function markOrderReady() {
  showConfirmation({
    title: "Sudah siap diambil?",

    description:
      "Pastikan bahan yang disanggupi " +
      "sudah disiapkan.",

    confirmLabel: "Siap diambil",

    onConfirm: () => {
      state.merchantStatus = "ready";
      changeScreen("answered");
    },
  });
}

function markOrderCollected() {
  showConfirmation({
    title: "Pesanan sudah diambil?",

    description:
      "Pastikan pesanan telah diserahkan.",

    confirmLabel: "Sudah diambil",

    onConfirm: () => {
      state.merchantStatus = "collected";
      changeScreen("answered");
    },
  });
}

function followUpReferral() {
  showConfirmation({
    title: "Tindak lanjuti rujukan?",

    description:
      "Tandai rujukan ini sebagai " +
      "sedang ditindaklanjuti.",

    confirmLabel: "Tindak lanjuti",

    onConfirm: () => {
      state.referralStatus = "followed-up";
      changeScreen("referral");
    },
  });
}

function finishReferral() {
  showConfirmation({
    title: "Selesaikan rujukan?",

    description:
      "Pastikan tindak lanjut rujukan " +
      "telah diselesaikan.",

    confirmLabel: "Selesai",

    onConfirm: () => {
      state.referralStatus = "finished";
      changeScreen("referral");
    },
  });
}

/* ========================================
   Event delegation
   ======================================== */

app.addEventListener("click", (event) => {
  const button = event.target.closest(
    "[data-action]"
  );

  if (!button) {
    return;
  }

  switch (button.dataset.action) {
    case "select-option":
      selectOption(button);
      break;

    case "submit-order":
      submitOrder();
      break;

    case "order-ready":
      markOrderReady();
      break;

    case "order-collected":
      markOrderCollected();
      break;

    case "open-referral":
      state.referralStatus = "opened";
      changeScreen("referral");
      break;

    case "follow-up":
      followUpReferral();
      break;

    case "finish-referral":
      finishReferral();
      break;

    case "reload":
      /*
       * Preview konflik saja.
       * Produksi mengambil versi
       * status terbaru dari server.
       */
      changeScreen("merchant");
      break;
  }
});

app.addEventListener("input", (event) => {
  const input = event.target;

  if (
    !(input instanceof HTMLInputElement) ||
    !input.dataset.priceItem
  ) {
    return;
  }

  const item = order.items.find(
    (entry) =>
      entry.id === Number(input.dataset.priceItem)
  );

  if (!item) {
    return;
  }

  const digits = input.value.replace(
    /[^0-9]/g,
    ""
  );

  item.newPrice = digits;
  input.value = digits;

  state.error = "";

  const error = document.getElementById(
    "order-error"
  );

  if (error) {
    error.textContent = "";
  }
});

/* ========================================
   Main renderer
   ======================================== */

function render() {
  app.setAttribute(
    "aria-label",
    "Halaman mitra NOURBIE, simulasi"
  );

  switch (state.screen) {
    case "merchant":
      renderMerchant();
      break;

    case "answered":
      renderAnswered();
      break;

    case "officer":
      renderOfficer();
      break;

    case "referral":
      renderReferral();
      break;

    case "expired":
      renderExpired();
      break;

    case "conflict":
      renderConflict();
      break;
  }
}

render();