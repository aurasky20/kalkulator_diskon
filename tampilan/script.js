const $ = (id) => document.getElementById(id);
const fmt = new Intl.NumberFormat("id-ID", { maximumFractionDigits: 2 });
const rupiah = (n) => "Rp " + fmt.format(n);
const mataUang = (n, kode) => new Intl.NumberFormat("id-ID", { style: "currency", currency: kode }).format(n);
const waktu = (iso) => new Intl.DateTimeFormat("id-ID", { dateStyle: "medium", timeStyle: "short" }).format(new Date(iso));

const PILIHAN = { persen: [5, 10, 20, 30, 50], nominal: [10000, 20000, 50000, 100000] };
let payload = null, hasilTerakhir = null, timer = null, kontrol = null;

// ---------- Penyimpanan riwayat (di browser, per perangkat) ----------
const KUNCI = "riwayat-diskon";
function bacaRiwayat() {
  try { return JSON.parse(localStorage.getItem(KUNCI)) || []; } catch { return []; }
}
function tulisRiwayat(data) {
  try { localStorage.setItem(KUNCI, JSON.stringify(data.slice(0, 50))); return true; } catch { return false; }
}

// ---------- API ----------
async function api(url, metode = "GET", data, signal) {
  const res = await fetch(url, {
    method: metode, signal,
    headers: { "Content-Type": "application/json" },
    body: data ? JSON.stringify(data) : undefined,
  });
  if (res.status === 204) return null;
  const json = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(json.galat || "Terjadi kesalahan. Coba lagi.");
  return json;
}

// ---------- Masukan ----------
const jenis = () => document.querySelector('input[name="jenis"]:checked').value;
const nilaiBulat = () => jenis() === "nominal";

function ambilAngka(teks, bulat) {
  if (bulat) return teks.replace(/\D/g, "");
  const t = teks.replace(",", ".").replace(/[^\d.]/g, "").split(".");
  return t.length > 1 ? t[0] + "." + t.slice(1).join("") : t[0];
}

function formatRibuan(input) {
  const digit = input.value.replace(/\D/g, "").slice(0, 13);
  input.value = digit ? fmt.format(Number(digit)) : "";
}

function bacaForm() {
  const harga = ambilAngka($("harga").value, true);
  const nilai = ambilAngka($("nilai").value, nilaiBulat());
  if (!harga || !nilai) return null;
  return { jenis: jenis(), harga, nilai, mata_uang: $("mata-uang").value };
}

// ---------- Tampilan hasil ----------
function tampilkan(kosong, galat, isi) {
  $("kosong").hidden = !kosong;
  $("galat").hidden = !galat;
  $("isi").hidden = !isi;
  $("nilai").parentElement.classList.toggle("salah", !!galat);
}

function tampilkanHasil(h) {
  hasilTerakhir = h;
  tampilkan(false, false, true);
  $("status").textContent = "";
  $("harga-akhir").textContent = rupiah(h.harga_akhir);
  $("r-harga").textContent = rupiah(h.harga_awal);
  $("r-diskon-label").textContent = "Diskon " + h.label.toLowerCase();
  $("r-diskon").textContent = h.jenis === "persen" ? fmt.format(h.nilai_diskon) + "%" : rupiah(h.nilai_diskon);
  $("r-hemat").textContent = `${rupiah(h.potongan)} (${fmt.format(h.persen_hemat)}%)`;

  const k = h.konversi;
  $("konversi").hidden = !k;
  if (k) {
    $("konversi").textContent = "≈ " + mataUang(k.harga_akhir, k.kode);
    if (k.sumber === "cadangan") {
      const cat = document.createElement("small");
      cat.textContent = "Kurs perkiraan (tidak terhubung ke kurs terbaru).";
      $("konversi").append(cat);
    }
  }
}

async function perbarui() {
  payload = bacaForm();
  if (kontrol) kontrol.abort();
  if (!payload) return tampilkan(true, false, false);
  kontrol = new AbortController();
  try {
    tampilkanHasil(await api("/api/hitung", "POST", payload, kontrol.signal));
  } catch (e) {
    if (e.name === "AbortError") return;
    $("galat").textContent = e.message;
    tampilkan(false, true, false);
  }
}

const tunda = () => { hasilTerakhir = null; clearTimeout(timer); timer = setTimeout(perbarui, 200); };

// ---------- Jenis diskon & pilihan cepat ----------
function aturJenis(kosongkan) {
  const nominal = nilaiBulat();
  $("awalan-nilai").hidden = !nominal;
  $("akhiran-nilai").hidden = nominal;
  $("nilai").inputMode = nominal ? "numeric" : "decimal";
  if (kosongkan) $("nilai").value = "";

  $("pilihan-cepat").replaceChildren(...PILIHAN[jenis()].map((n) => {
    const b = document.createElement("button");
    b.type = "button";
    b.dataset.nilai = n;
    b.textContent = nominal ? rupiah(n) : n + "%";
    return b;
  }));
  tandaiPilihan();
}

function tandaiPilihan() {
  const sekarang = ambilAngka($("nilai").value, nilaiBulat());
  $("pilihan-cepat").querySelectorAll("button").forEach((b) =>
    b.setAttribute("aria-pressed", String(b.dataset.nilai === sekarang)));
}

// ---------- Riwayat ----------
function buatTombol(teks, kelas, aksi) {
  const b = document.createElement("button");
  b.type = "button";
  b.textContent = teks;
  b.className = kelas;
  b.addEventListener("click", aksi);
  return b;
}

function buatItem(item) {
  const li = document.createElement("li");
  li.className = "item-riwayat";

  const utama = document.createElement("span");
  utama.className = "utama";
  utama.textContent = `${rupiah(item.harga_awal)} → ${rupiah(item.harga_akhir)}`;

  const nilai = item.jenis === "persen" ? fmt.format(item.nilai_diskon) + "%" : rupiah(item.nilai_diskon);
  const kecil = document.createElement("span");
  kecil.className = "rincian-kecil";
  kecil.textContent = `Diskon ${item.label.toLowerCase()} ${nilai}, hemat ${rupiah(item.potongan)}`
    + (item.mata_uang ? ` · ≈ ${mataUang(item.harga_akhir_konversi, item.mata_uang)}` : "");

  const w = document.createElement("span");
  w.className = "waktu";
  w.textContent = waktu(item.waktu);

  const aksi = document.createElement("div");
  aksi.className = "tombol-item";
  aksi.append(
    buatTombol("Pakai lagi", "", () => isiForm(item)),
    buatTombol("Hapus", "hapus", () => { tulisRiwayat(bacaRiwayat().filter((x) => x.id !== item.id)); muatRiwayat(); }),
  );

  li.append(utama, kecil, w, aksi);
  return li;
}

function muatRiwayat() {
  const data = bacaRiwayat();
  $("daftar-riwayat").replaceChildren(...data.map(buatItem));
  $("riwayat-kosong").hidden = data.length > 0;
  $("hapus-semua").hidden = data.length === 0;
  $("jumlah-riwayat").textContent = data.length;
  $("jumlah-riwayat").hidden = data.length === 0;
}

function aturPanel(buka) {
  $("panel-riwayat").inert = !buka;
  $("panel-riwayat").classList.toggle("terbuka", buka);
  $("tirai").classList.toggle("terbuka", buka);
  $("buka-riwayat").setAttribute("aria-expanded", String(buka));
  document.body.classList.toggle("panel-terbuka", buka);
}

function isiForm(item) {
  document.querySelector(`input[name="jenis"][value="${item.jenis}"]`).checked = true;
  aturJenis(true);
  $("harga").value = Math.round(item.harga_awal);
  formatRibuan($("harga"));
  $("nilai").value = item.nilai_diskon;
  if (nilaiBulat()) formatRibuan($("nilai"));
  $("mata-uang").value = item.mata_uang || "IDR";
  aturPanel(false);
  tandaiPilihan();
  perbarui();
  $("harga").scrollIntoView({ behavior: "smooth", block: "center" });
}

// ---------- Event ----------
$("harga").addEventListener("input", () => { formatRibuan($("harga")); tunda(); });
$("nilai").addEventListener("input", () => {
  if (nilaiBulat()) formatRibuan($("nilai"));
  tandaiPilihan();
  tunda();
});
$("mata-uang").addEventListener("change", perbarui);

document.querySelectorAll('input[name="jenis"]').forEach((r) =>
  r.addEventListener("change", () => { aturJenis(true); perbarui(); }));

$("pilihan-cepat").addEventListener("click", (e) => {
  const b = e.target.closest("button");
  if (!b) return;
  $("nilai").value = b.dataset.nilai;
  if (nilaiBulat()) formatRibuan($("nilai"));
  tandaiPilihan();
  perbarui();
});

$("simpan").addEventListener("click", () => {
  const h = hasilTerakhir;
  if (!h) return;
  const item = {
    id: Date.now(), waktu: new Date().toISOString(),
    jenis: h.jenis, label: h.label, harga_awal: h.harga_awal, nilai_diskon: h.nilai_diskon,
    potongan: h.potongan, harga_akhir: h.harga_akhir,
    mata_uang: h.konversi ? h.konversi.kode : null,
    harga_akhir_konversi: h.konversi ? h.konversi.harga_akhir : null,
  };
  const ok = tulisRiwayat([item, ...bacaRiwayat()]);
  $("status").textContent = ok ? "Tersimpan di riwayat." : "Browser menolak menyimpan riwayat.";
  muatRiwayat();
});

$("buka-riwayat").addEventListener("click", () => { aturPanel(true); $("tutup-riwayat").focus(); });
const tutupPanel = () => { aturPanel(false); $("buka-riwayat").focus(); };
// $("tutup-riwayat").addEventListener("click", tutupPanel);
$("tirai").addEventListener("click", tutupPanel);
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape" && $("panel-riwayat").classList.contains("terbuka")) tutupPanel();
});

$("hapus-semua").addEventListener("click", () => {
  if (!confirm("Hapus semua riwayat perhitungan?")) return;
  tulisRiwayat([]);
  muatRiwayat();
});

aturJenis(false);
muatRiwayat();
