# 9sweep Companion App Roadmap (Wang `.wg` + WanGUI)

Dokumen pengingat ide lanjutan untuk membangun **software konfigurator 9sweep sendiri** menggunakan **Wang (`.wg`)** dan **WanGUI** begitu hardware & firmware dasar (`ZMK`) sudah berjalan.

**Status:** Ide / Backlog (dibuat `2026-12-31`)
**Tujuan Utama:** Ganti mode keyboard, edit keymap/layer, cek status profil, dan export config **langsung dari aplikasi ringan buatan sendiri** (native, cepat, hemat RAM, tidak perlu buka website berat).

---

## 1. Kenapa Pakai Wang + WanGUI

- Ringan dan native (sejalan dengan filosofi hardware `9sweep` yang minimalis).
- Bisa jadi aplikasi pendamping *open-source* unik untuk `github.com/madnaen/9sweep` (tidak sekadar pakai ZMK Studio / Vial biasa).
- Terpisah bersih dari firmware: bisa dipakai juga oleh pengguna split keyboard 36 tombol lain.

---

## 2. Daftar Fitur MVP (Yang Wajib Ada Dulu)

1. **Switcher Mode / Konsep Keymap Cepat (1 Klik):**
   - **Layout huruf:** `QWERTY` / `Colemak-DH` / `Gaming` / `Coding`.
   - **Konsep / filosofi input 36 tombol:**
     - `9sweep Native (3-Zone Sweep)`: baris huruf murni (nol delay/typo), `NAV` + `Mac Mod` kumpul di 1 tangan, simbol coding *mirror pairs* (`()`, `[]`, `{}`, `<>`, `=>`, `->`), 4 combo aman (`Q+W = Esc`, `U+I = Tab`, `J+K = Backspace`, `F+J = Caps Word`), plus toggle instan `Typing/Coding <-> Gaming`. *(Kandidat default khas `9sweep`.)*
     - `Classic (Layer + Combo ringan)`: ala Seniply, tahan jempol untuk layer (`NAV`, `NUM`, `SYM`, `FN`), baris huruf bersih tanpa delay + combo esensial.
     - `Miryoku (Home Row Mods)`: tahan `A/S/D/F` & `J/K/L/;` jadi modifier `Ctrl/Alt/Cmd/Shift` dengan slider tuning `tapping-term-ms` & `require-prior-idle-ms`.
     - `Callum (One-Shot Mods)`: modifier sekali pencet lalu lepas di layer `NAV`/`SYM` (nol delay & anti salah tekan saat ngetik cepat).
     - `Combo-Heavy`: combo 2 tombol bersebelahan untuk `Esc`, `Enter`, `Backspace`, `Tab`, `Caps Word`.
     - `Chording / Auto-Word` *(opsional eksperimen, mirip CharaChorder / Plover)*: tekan beberapa huruf barengan jadi 1 kata utuh (misal `M + N` -> `makan`, `Y + G` -> `yang`, `D + G` -> `dengan`) atau *text expansion* snippet kode.
   - **Switch profil layer:** `Base`, `Nav`, `Num`, `Sym`, `Fn`, `BLE/System`.
2. **Visual 36-Key Map (3x5 + 3 Thumb per Sisi):**
   - Klik tombol untuk ganti keycode, *tap-hold* (home row mods), atau combo.
   - Tanda khusus untuk `L31` (F) / `R31` (J) dan thumb utama (`LT1` / `RT1`).
3. **Export / Sync ke Firmware:**
   - Tahap awal (paling aman): generate/update file `firmware/zmk-config/config/chocofi.keymap` lalu push untuk auto-build `.uf2` di GitHub Actions.
   - Tahap lanjut (opsional): komunikasi langsung ke keyboard via **USB/BLE** (misal ZMK Studio protocol atau serial custom untuk mode wired) supaya perubahan terasa instan tanpa flash ulang.
4. **Live Key Tester:**
   - Tampilkan tombol mana yang sedang ditekan di layar (berguna banget saat baru selesai solder / cek switch hotswap).
5. **Profil & Backup JSON:**
   - Simpan & muat ulang preset keymap (`work.json`, `gaming.json`, `default.json`).

---

## 3. Ide Fitur Pintar di Laptop / WanGUI (Bukan di Chip `nRF52840`)

Chip `nRF52840` cuma punya `256 KB` RAM / `1 MB` Flash, jadi fitur pintar ditaruh di aplikasi pendamping **WanGUI** (nol biaya hardware, nol boros baterai):

- **Auto-Tuner `tapping-term` & `timeout-ms`:** pantau pola salah tekan / *backspace* sesaat setelah combo atau *tap-hold*, lalu sarankan tuning angka timing otomatis.
- **Heatmap Penggunaan Tombol:** tampilkan warna panas tombol mana yang paling sering dipakai untuk optimasi posisi `SYM`/`NAV` khusus tangan sendiri.
- **Dictionary Chording / Auto-Word (Indonesia + Coding):** editor daftar chord singkat (terinspirasi **CharaChorder / Plover / ZMK Text Expansion**) yang bisa di-compile jadi *combo macro* ZMK atau dijalankan di OS companion.
  - Catatan batas: di `nRF52840` ZMK, chord aman untuk puluhan-ratusan kata inti paling sering; kamus ribuan kata + prediksi AI lebih cocok jalan di laptop (WanGUI / OS helper).
- **Natural-Language Layer Generator:** ketik *"buatkan layer buat Neovim + tmux"* atau *"mode Figma"*, lalu WanGUI generate `.keymap` ZMK dan cek konflik combo lewat `karac`.
- **1 Tombol / Combo "AI Trigger":** misal `FN + A` untuk panggil asisten AI di MacBook.
- Indikator baterai split kiri & kanan (saat BLE aktif).
- Preview cepat kombinasi layer/tap-hold dan cheat-sheet shortcut di overlay ringan.
- Import langsung dari `planner/plan.json` (biar layout yang sudah dirancang di web planner bisa langsung masuk ke aplikasi WanGUI).
- Integrasi cek logika dengan model `kara/9sweep.kr` (validasi konflik combo/layer sebelum di-build).

---

## 4. OS Action & Global Shortcut Engine (`9sweep GUI` / WanGUI)

Bisa banget dibuat **tanpa nunggu custom USB/BLE protocol**, langsung jalan dari hari pertama pakai teknik **`Hyper Key` (`Cmd + Ctrl + Opt + Shift`)**:

1. **Cara kerja sederhana:**
   - Keyboard `9sweep` mengirim kombinasi unik yang tidak bentrok dengan aplikasi lain (misal `Hyper + T`, `Hyper + S`, `Hyper + V`).
   - Aplikasi pendamping `9sweep GUI` (Wang + WanGUI) berjalan ringan di latar belakang / menu bar, menangkap kombinasi tersebut, lalu menjalankan aksi OS:
     - **App Launcher / Focus Switcher:** buka atau pindah langsung ke aplikasi favorit (Terminal, Browser, Editor, Finder, Notes).
     - **Screenshot Instan:** *full screen*, area seleksi, atau langsung masuk *clipboard*.
     - **Clipboard & Prompt Snippet Manager:** *multi-slot* copy/paste, template *prompt* AI, dan *text expansion* (`m+n -> makan`, email, perintah Git).
     - **Auto-Switch Profil per Aplikasi:** deteksi aplikasi aktif (misal buka game -> otomatis `GAME`, buka editor -> `Coding`).
     - **AI Assistant Trigger:** kirim teks terpilih (*selection*) ke asisten AI atau aktifkan *dictation*.
2. **Kelebihan:** nol beban ekstra di chip `nRF52840`, tidak menguras baterai LiPo, dan tetap berfungsi bahkan saat *firmware* standar ZMK belum diubah.
3. **Catatan keamanan:** di macOS nanti perlu izin **Accessibility** (dan **Screen Recording** jika fitur screenshot ditangani sendiri di luar utilitas bawaan `screencapture`).

---

## 5. Updater Firmware 1-Klik (`UF2` via GitHub Releases)

**Bisa banget dan sangat aman**, karena `nRF52840 SuperMini / Pro Micro` memakai **UF2 mass-storage bootloader**:

1. **Build Otomatis di GitHub Actions:** setiap rilis di `madnaen/9sweep` mem-build `9sweep_left.uf2`, `9sweep_right.uf2`, dan `settings_reset.uf2` ke **GitHub Releases** lengkap dengan checksum `SHA-256`.
2. **Alur 1-Klik di `9sweep GUI`:**
   - Cek & unduh versi firmware terbaru (verifikasi `SHA-256`).
   - Panduan layar singkat: colok USB-C -> double-tap tombol `RST` (atau tekan `FN + BOOT`).
   - Deteksi otomatis drive bootloader (`NICENANO` / UF2 mount) lalu salin file `.uf2` yang sesuai (`LEFT` atau `RIGHT`).
   - Tombol **Recovery (`settings_reset.uf2`)** tersedia kalau kedua sisi split gagal *pair* Bluetooth.
3. **Catatan jujur batas hardware:**
   - Update firmware tetap lewat **kabel USB-C** (bootloader UF2 bawaan tidak mendukung OTA firmware lewat Bluetooth secara default).
   - Perubahan **keymap harian tanpa flash ulang** nantinya bisa memanfaatkan **ZMK Studio** (live edit via USB/BLE) sambil tetap menyimpan *backup* `.keymap` di Git.

---

## 6. Urutan Pengerjaan yang Disarankan

1. **Selesaikan dulu hardware + `firmware/zmk-config/`:** pastikan 36 tombol & BLE berfungsi normal di keyboard fisik.
2. **Tentukan format schema keymap tunggal** (misal `keymap.json`) yang dipakai bersama oleh web planner, Kara `.kr`, dan generator `.keymap` ZMK.
3. **Bangun prototipe WanGUI paling kecil:**
   - Tampilkan 36 tombol dari `keymap.json`.
   - 1 tombol ganti mode (`QWERTY` <-> `Colemak-DH` <-> `Gaming`).
   - 1 tombol `Export ZMK .keymap`.
4. **Tambahkan editor tombol + live key tester + backup preset.**
5. **Eksperimen live sync (tanpa re-flash)** kalau protokol ZMK Studio / USB serial sudah stabil dipakai.

---

## 7. Catatan Terkait

- Repo utama: `https://github.com/madnaen/9sweep`
- Referensi layer saat ini: `planner/plan.json` dan `docs/04-database-schema.md`
- Referensi keycap ID fisik (buat mapping layout): `cad/keycaps/9sweep-v2/README.md` (`L00..L42`, `R00..R42`, `LT0..RT2`)
- **Reminder:** Cek API & versi terbaru **Wang (`.wg`) + WanGUI** saat mulai fase ini, jangan asumsikan signature API sebelum dibaca langsung dari dokumentasi/repo resminya.
