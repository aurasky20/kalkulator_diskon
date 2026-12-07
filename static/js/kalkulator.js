import * as api from "./api.js";
import { ambilAngka, angka, formatBulat, mataUang, rupiah } from "./format.js";

const PILIHAN = {
  persen: [5, 10, 20, 30, 50],
  nominal: [10000, 20000, 50000, 100000],
};

const $ = (id) => document.getElementById(id);
const el = {
  harga: $("harga"), nilai: $("nilai"), mataUang: $("mata-uang"),
  awalanNilai: $("awalan-nilai"), akhiranNilai: $("akhiran-nilai"), cepat: $("pilihan-cepat"),
  kosong: $("kosong"), galat: $("galat"), isi: $("isi"),
  hargaAkhir: $("harga-akhir"), konversi: $("konversi"),
  rHarga: $("r-harga"), rDiskonLabel: $("r-diskon-label"), rDiskon: $("r-diskon"), rHemat: $("r-hemat"),
  simpan: $("simpan"), status: $("status"),
};

const jenisAktif = () => document.querySelector('input[name="jenis"]:checked');
const bulatNilai = () => jenisAktif().value === "nominal";

export function mulaiKalkulator({ saatSimpan }) {
  let timer = null;
  let kontrol = null;
  let payload = null;

  const bacaPayload = () => {
    const harga = ambilAngka(el.harga.value, true);
    const nilai = ambilAngka(el.nilai.value, bulatNilai());
    if (!harga || !nilai) return null;
    return { jenis: jenisAktif().value, harga, nilai, mata_uang: el.mataUang.value };
  };

  function tampilkanKosong() {
    el.kosong.hidden = false; el.galat.hidden = true; el.isi.hidden = true;
    el.nilai.parentElement.classList.remove("salah");
  }

  function tampilkanGalat(pesan) {
    el.kosong.hidden = true; el.isi.hidden = true;
    el.galat.hidden = false; el.galat.textContent = pesan;
    el.nilai.parentElement.classList.add("salah");
  }

  function tampilkanHasil(h) {
    el.kosong.hidden = true; el.galat.hidden = true; el.isi.hidden = false;
    el.nilai.parentElement.classList.remove("salah");
    el.status.textContent = "";

    el.hargaAkhir.textContent = rupiah(h.harga_akhir);
    el.rHarga.textContent = rupiah(h.harga_awal);
    el.rDiskonLabel.textContent = `Diskon ${h.label.toLowerCase()}`;
    el.rDiskon.textContent = h.jenis === "persen" ? `${angka(h.nilai_diskon)}%` : rupiah(h.nilai_diskon);
    el.rHemat.textContent = `${rupiah(h.potongan)} (${angka(h.persen_hemat)}%)`;

    if (h.konversi) {
      el.konversi.hidden = false;
      el.konversi.replaceChildren(`≈ ${mataUang(h.konversi.harga_akhir, h.konversi.kode)}`);
      if (h.konversi.sumber === "cadangan") {
        const cat = document.createElement("small");
        cat.textContent = "Kurs perkiraan (tidak terhubung ke kurs terbaru).";
        el.konversi.append(cat);
      }
    } else {
      el.konversi.hidden = true;
    }

  }

  async function perbarui() {
    payload = bacaPayload();
    if (kontrol) kontrol.abort();
    if (!payload) return tampilkanKosong();
    kontrol = new AbortController();
    try {
      tampilkanHasil(await api.hitung(payload, kontrol.signal));
    } catch (e) {
      if (e.name !== "AbortError") tampilkanGalat(e.message);
    }
  }

  const tunda = () => { clearTimeout(timer); timer = setTimeout(perbarui, 200); };

  function aturJenis(kosongkan) {
    const nominal = bulatNilai();
    el.awalanNilai.hidden = !nominal;
    el.akhiranNilai.hidden = nominal;
    el.nilai.inputMode = nominal ? "numeric" : "decimal";
    if (kosongkan) el.nilai.value = "";
    el.cepat.replaceChildren(...PILIHAN[jenisAktif().value].map((n) => {
      const b = document.createElement("button");
      b.type = "button";
      b.textContent = nominal ? rupiah(n) : `${n}%`;
      b.dataset.nilai = n;
      b.setAttribute("aria-pressed", "false");
      return b;
    }));
    tandaiPilihan();
  }

  function tandaiPilihan() {
    const sekarang = ambilAngka(el.nilai.value, bulatNilai());
    el.cepat.querySelectorAll("button").forEach((b) =>
      b.setAttribute("aria-pressed", String(b.dataset.nilai === sekarang)));
  }

  // --- Event
  el.harga.addEventListener("input", () => { formatBulat(el.harga); tunda(); });
  el.nilai.addEventListener("input", () => {
    if (bulatNilai()) formatBulat(el.nilai);
    tandaiPilihan(); tunda();
  });
  el.mataUang.addEventListener("change", perbarui);
  document.querySelectorAll('input[name="jenis"]').forEach((r) =>
    r.addEventListener("change", () => { aturJenis(true); perbarui(); }));
  el.cepat.addEventListener("click", (e) => {
    const b = e.target.closest("button");
    if (!b) return;
    el.nilai.value = b.dataset.nilai;
    if (bulatNilai()) formatBulat(el.nilai);
    tandaiPilihan(); perbarui();
  });

  el.simpan.addEventListener("click", async () => {
    if (!payload) return;
    el.simpan.disabled = true;
    try {
      await saatSimpan(payload);
      el.status.textContent = "Tersimpan di riwayat.";
    } catch (e) {
      el.status.textContent = e.message;
    } finally {
      el.simpan.disabled = false;
    }
  });

  aturJenis(false);

  return {
    /** Isi ulang formulir dari satu baris riwayat. */
    isiForm(item) {
      document.querySelector(`input[name="jenis"][value="${item.jenis}"]`).checked = true;
      aturJenis(true);
      el.harga.value = String(Math.round(item.harga_awal));
      formatBulat(el.harga);
      el.nilai.value = String(item.nilai_diskon);
      if (bulatNilai()) formatBulat(el.nilai);
      el.mataUang.value = item.mata_uang || "IDR";
      tandaiPilihan();
      perbarui();
      el.harga.scrollIntoView({ behavior: "smooth", block: "center" });
    },
  };
}
