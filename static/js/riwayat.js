import * as api from "./api.js";
import { angka, mataUang, rupiah, waktu } from "./format.js";

const daftar = document.getElementById("daftar-riwayat");
const kosong = document.getElementById("riwayat-kosong");
const hapusSemua = document.getElementById("hapus-semua");

function buatTombol(teks, kelas, aksi) {
  const b = document.createElement("button");
  b.type = "button";
  b.textContent = teks;
  if (kelas) b.className = kelas;
  b.addEventListener("click", aksi);
  return b;
}

function buatItem(item, { saatPakai, saatHapus }) {
  const li = document.createElement("li");
  li.className = "item-riwayat";

  const utama = document.createElement("span");
  utama.className = "utama";
  utama.textContent = `${rupiah(item.harga_awal)} → ${rupiah(item.harga_akhir)}`;

  const nilai = item.label === "Persentase" ? `${angka(item.nilai_diskon)}%` : rupiah(item.nilai_diskon);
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
    buatTombol("Pakai lagi", "", () => saatPakai(item)),
    buatTombol("Hapus", "hapus", () => saatHapus(item.id)),
  );

  li.append(utama, kecil, w, aksi);
  return li;
}

export function mulaiRiwayat({ saatPakai }) {
  async function muat() {
    let data = [];
    try { data = await api.daftarRiwayat(); } catch { /* biarkan kosong */ }
    daftar.replaceChildren(...data.map((item) => buatItem(item, { saatPakai, saatHapus: hapus })));
    kosong.hidden = data.length > 0;
    hapusSemua.hidden = data.length === 0;
  }

  async function hapus(id) {
    await api.hapusRiwayat(id);
    await muat();
  }

  hapusSemua.addEventListener("click", async () => {
    if (!confirm("Hapus semua riwayat perhitungan?")) return;
    await api.hapusSemua();
    await muat();
  });

  return { muat };
}
