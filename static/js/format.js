const angkaId = new Intl.NumberFormat("id-ID", { maximumFractionDigits: 2 });

export const angka = (n) => angkaId.format(n);
export const rupiah = (n) => `Rp ${angkaId.format(n)}`;

export function mataUang(n, kode) {
  return new Intl.NumberFormat("id-ID", { style: "currency", currency: kode }).format(n);
}

export function waktu(iso) {
  return new Intl.DateTimeFormat("id-ID", { dateStyle: "medium", timeStyle: "short" }).format(new Date(iso));
}

/** Ubah teks masukan menjadi string angka untuk dikirim ke server ("" bila kosong). */
export function ambilAngka(teks, bulat) {
  if (bulat) return teks.replace(/\D/g, "");
  const bersih = teks.replace(",", ".").replace(/[^\d.]/g, "");
  const [depan, ...sisa] = bersih.split(".");
  return sisa.length ? `${depan}.${sisa.join("")}` : depan;
}

/** Beri pemisah ribuan saat mengetik angka bulat. */
export function formatBulat(input) {
  const digit = input.value.replace(/\D/g, "").slice(0, 13);
  input.value = digit ? angkaId.format(Number(digit)) : "";
}
