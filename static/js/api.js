async function kirim(url, opsi = {}) {
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...opsi,
  });
  if (res.status === 204) return null;
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.galat || "Terjadi kesalahan. Coba lagi.");
  return data;
}

const badan = (payload) => ({ method: "POST", body: JSON.stringify(payload) });

export const hitung = (payload, signal) => kirim("/api/hitung", { ...badan(payload), signal });
export const simpan = (payload) => kirim("/api/riwayat", badan(payload));
export const daftarRiwayat = () => kirim("/api/riwayat");
export const hapusRiwayat = (id) => kirim(`/api/riwayat/${id}`, { method: "DELETE" });
export const hapusSemua = () => kirim("/api/riwayat", { method: "DELETE" });
