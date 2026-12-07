import * as api from "./api.js";
import { mulaiKalkulator } from "./kalkulator.js";
import { mulaiRiwayat } from "./riwayat.js";

let kalkulator;
const riwayat = mulaiRiwayat({ saatPakai: (item) => kalkulator.isiForm(item) });

kalkulator = mulaiKalkulator({
  saatSimpan: async (payload) => {
    await api.simpan(payload);
    await riwayat.muat();
  },
});

riwayat.muat();
