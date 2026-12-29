# NOURBIE Mobile

Aplikasi Expo dan React Native dalam workspace NOURBIE. Rute menggunakan Expo Router di `src/app`.

Saat ini aplikasi adalah preview frontend: hasil klinis dan menu masih memakai data contoh, belum terhubung ke mesin klinis, penyimpanan sesi, atau API. Jangan gunakan untuk keputusan klinis atau memasukkan data anak nyata. Penghapusan data, pesanan, dan rujukan pada layar masih simulasi.

## Menjalankan

Dari root workspace, pasang dependency dengan `pnpm install`, lalu jalankan `pnpm mobile`. Perintah `pnpm mobile:android` dan `pnpm mobile:web` tersedia untuk membuka target tersebut.

Dari `apps/mobile`, pemeriksaan statis dapat dijalankan dengan:

```bash
pnpm exec tsc --noEmit
pnpm exec eslint src
```

## Struktur dan design system

- `src/app`: layar dan layout Expo Router.
- `src/components/ui`: komponen dasar; `src/components/blocks`: komponen gabungan.
- `src/theme`: palet, warna semantik, tipografi, jarak, radius, dan ukuran bersama.
- `src/data` dan `src/lib`: data serta fungsi pendukung aplikasi.
- `assets`: ilustrasi dan aset aplikasi; ikon dan splash dikonfigurasi di `app.json`.

Font Plus Jakarta Sans dikonfigurasi lewat plugin `expo-font` untuk Android/iOS dan dimuat pada root layout untuk web. Layar `src/app/dev/komponen.tsx` menyediakan katalog komponen untuk peninjauan visual.
