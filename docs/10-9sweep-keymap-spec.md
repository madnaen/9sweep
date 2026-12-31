# 9sweep Vibe v1.0: Spesifikasi Lengkap Keymap (36-Key Split)

**Status:** Final Draft (Siap diuji di `/playground` dan di-port ke `firmware/zmk-config/`)  
**Dasar Matematis:** [09-9sweep-keymap-study.md](file:///Users/mac/Developer/OpenSource/naen-sweep/docs/09-9sweep-keymap-study.md) ([analyze_keymap.py](file:///Users/mac/Developer/OpenSource/naen-sweep/research/analyze_keymap.py))  
**Hardware:** [Chocofi](https://github.com/pashutk/chocofi) 36 tombol (`3x5` + `3` *thumb* per sisi), keycaps [9sweep-v2](file:///Users/mac/Developer/OpenSource/naen-sweep/cad/keycaps/9sweep-v2/README.md) (`L00..R42`, `LT0..RT2`)  
**Fokus:** Pengetikan kalimat Bahasa Indonesia + Inggris dan *vibe coding* (prompting AI, revisi cepat, *zero delay*)

---

## 1. Prinsip Inti

1. **Zero Home Row Mods (No-HRM):** baris huruf murni tanpa *delay* dan nol salah tekan modifier saat mengetik cepat atau bermain *game*.
2. **Cross-Hand Layer Hold:** tombol jempol penahan *layer* selalu berseberangan tangan dengan area ketik utama.
3. **Mod-Morph `:` / `;` di `R1C4` Kanan:** *tap* menghasilkan `:`, *Shift+tap* menghasilkan `;` (memangkas *layer trips* `-6,4%` di dokumen teknis hingga `-22,9%` di *prompt* percakapan).
4. **Dual-Base:** Layer `0` (`BASE`) memakai `QWERTY Vibe` (langsung cepat hari pertama); Layer `1` (`CLMK`) memakai `Colemak-DH Vibe` (`-16,9%` *effort*, `-85%` *SFB*).
5. **Selaras dengan Simbol Fisik Keycap `-` / `9` / `^`.**

---

## 2. Pemetaan 6 Tombol Jempol

| Sisi | Matrix | ID Keycap | Fisik | Tap | Hold | Area Utama Saat Ditahan |
|---|---|---|---|---|---|---|
| Kiri | `L_R3C2` | `LT0` | **`-`** | `ESC` | `SYM` | Simbol *technical prose* & kode di kanan |
| Kiri | `L_R3C3` | `LT1` | **`9`** | `SPC` | `NAV` | Panah *inverted-T* di kanan + Mod Mac di kiri |
| Kiri | `L_R3C4` | `LT2` | **`^`** | `TAB` | `One-Shot SHFT` | Kapital awal kalimat tanpa menahan jari |
| Kanan | `R_R3C4` | `RT2` | **`^`** | `BSPC` | `NUM` | Numpad `0-9` di kiri |
| Kanan | `R_R3C3` | `RT1` | **`9`** | `ENT` *(kirim)* | `One-Shot SHFT` | Enter & kapital |
| Kanan | `R_R3C2` | `RT0` | **`-`** | `DEL` | `FN` | `F1-F12`, BT, toggle `CLMK`/`GAME`, `VOICE` |

---

## 3. Diagram 7 Layer

### Layer 0: `BASE` (`QWERTY Vibe`, Default)

```text
Kiri (L00..L42)                    Kanan (R40..R02)
+-----+-----+-----+-----+-----+    +-----+-----+-----+-----+-----+
|  Q  |  W  |  E  |  R  |  T  |    |  Y  |  U  |  I  |  O  |  P  |
|  A  |  S  |  D  | *F* |  G  |    |  H  | *J* |  K  |  L  | :/; |
|  Z  |  X  |  C  |  V  |  B  |    |  N  |  M  |  ,  |  .  | //? |
+-----+-----+-----+-----+-----+    +-----+-----+-----+-----+-----+
            | ESC | SPC | TAB |    | BSPC| ENT | DEL |
            | SYM | NAV | SHFT|    | NUM | SHFT| FN  |
            | [-] | [9] | [^] |    | [^] | [9] | [-] |
```

### Layer 1: `CLMK` (`Colemak-DH Vibe`, Toggle dari `FN`)

```text
+-----+-----+-----+-----+-----+    +-----+-----+-----+-----+-----+
|  Q  |  W  |  F  |  P  |  B  |    |  J  |  L  |  U  |  Y  | :/; |
|  A  |  R  |  S  | *T* |  G  |    |  M  | *N* |  E  |  I  |  O  |
|  Z  |  X  |  C  |  D  |  V  |    |  K  |  H  |  ,  |  .  | //? |
+-----+-----+-----+-----+-----+    +-----+-----+-----+-----+-----+
            | ESC | SPC | TAB |    | BSPC| ENT | DEL |
            | SYM | NAV | SHFT|    | NUM | SHFT| FN  |
```

### Layer 2: `NAV` (Tahan `LT1` / `9` Kiri)

```text
+-----+-----+-----+-----+-----+    +-----+-----+-----+-----+-----+
|     |     |     |     |     |    | PGUP| HOME|  UP | END | INS |
| CMD | OPT | CTRL| SHFT|     |    | PGDN| LEFT| DOWN| RGHT| DEL |
| UNDO| CUT | COPY| PSTE|     |    |     | PREV| PLAY| NEXT|     |
+-----+-----+-----+-----+-----+    +-----+-----+-----+-----+-----+
            | --- |HELD | --- |    |OBSPC|S+ENT| DEL |
```

*`OBSPC` = `Option+BSPC` (hapus 1 kata), `S+ENT` = `Shift+Enter` (baris baru di chat AI).*

### Layer 3: `NUM` (Tahan `RT2` / `^` Kanan -> Ngetik di Kiri)

```text
+-----+-----+-----+-----+-----+    +-----+-----+-----+-----+-----+
|  +  |  7  |  8  |  9  |  -  |    |     |     |     |     |     |
|  *  |  4  |  5  |  6  |  /  |    |     | SHFT| CTRL| OPT | CMD |
|  =  |  1  |  2  |  3  |  .  |    |     |     |     |     |     |
+-----+-----+-----+-----+-----+    +-----+-----+-----+-----+-----+
            |  ,  |  0  | BSPC|    |HELD | --- | --- |
```

### Layer 4: `SYM` (Tahan `LT0` / `-` Kiri -> Ngetik di Kanan)

Simbol *technical prose* paling sering (`-`, `(`, `)`, `'`, `"`) duduk tepat di baris tengah dan atas tangan kanan.

```text
+-----+-----+-----+-----+-----+    +-----+-----+-----+-----+-----+
|  !  |  @  |  #  |  $  |  %  |    |  ^  |  &  |  (  |  )  |  |  |
|     |     |     |     |     |    |  _  |  -  |  '  |  "  |  `  |
|     |     |     |     |     |    |  +  |  =  |  [  |  ]  |  \  |
+-----+-----+-----+-----+-----+    +-----+-----+-----+-----+-----+
            |HELD | --- | --- |    |  {  |  }  |  ~  |
```

*Catatan: `<` dan `>` tetap mudah diakses via `Shift+,` dan `Shift+.` langsung di `BASE`.*

### Layer 5: `FN` (Tahan `RT0` / `-` Kanan -> Ngetik di Kiri)

```text
+-----+-----+-----+-----+-----+    +-----+-----+-----+-----+-----+
|  F1 |  F2 |  F3 |  F4 |  F5 |    | BOOT| OUT | VOL-| VOL+| MUTE|
|  F6 |  F7 |  F8 |  F9 | F10 |    | TG_C| TG_G| BRI-| BRI+|VOIC |
| F11 | F12 | BT0 | BT1 | BT2 |    | RST |     |     |     |     |
+-----+-----+-----+-----+-----+    +-----+-----+-----+-----+-----+
            | BT3 | BT4 |BTCLR|    | --- | --- |HELD |
```

*`OUT` = `&out OUT_TOG` (pindah USB kiri <-> BLE), `BT0-BT4` = `&bt BT_SEL 0..4`, `BTCLR` = `&bt BT_CLR`, `RST` = `&sys_reset`, `TG_C` = toggle `CLMK`, `TG_G` = toggle `GAME`, `VOIC` = `C_VOICE_COMMAND`.*

### Layer 6: `GAME` (Semua Combo & Tap-Hold Dimatikan)

```text
+-----+-----+-----+-----+-----+    +-----+-----+-----+-----+-----+
|  Q  |  W  |  E  |  R  |  T  |    |  Y  |  U  |  I  |  O  |  P  |
|  A  |  S  |  D  |  F  |  G  |    |  H  |  J  |  K  |  L  |  ;  |
|  Z  |  X  |  C  |  V  |  B  |    |  N  |  M  |  ,  |  .  |  /  |
+-----+-----+-----+-----+-----+    +-----+-----+-----+-----+-----+
            | ESC | SPC | TAB |    | BSPC| ENT | FN  |
```

---

## 4. Daftar Combo Aman & Timing ZMK

| Combo | Output | Fungsi Utama (*Vibe Coding*) |
|---|---|---|
| `Q + W` | `ESC` | Batal dialog / keluar mode Vim tanpa pindah jempol |
| `U + I` | `TAB` | Autocomplete & navigasi cepat |
| `J + K` | `Option + BSPC` | Hapus 1 kata penuh saat merevisi kalimat/*prompt* |
| `K + L` | `Shift + Enter` | Baris baru di *chat* AI tanpa kepencet kirim |
| `F + J` | `Caps Word` | Kapital otomatis 1 kata (mati saat spasi) |

**Parameter awal ZMK (`firmware/zmk-config/config/corne.keymap`, akan diuji & disesuaikan pada hardware fisik):**
- `tapping-term-ms = 185`
- `flavor = "balanced"`
- `quick-tap-ms = 175` (menahan *double-tap* `SPC`/`BSPC` untuk *repeat*)
- Combo: `timeout-ms = 32`, `require-prior-idle-ms = 120`, dibatasi ke `layers = <BASE>` (`QWERTY`) agar mengetik `ne`/`ei` di `Colemak-DH` dan mode `GAME` aman dari salah tekan
- One-Shot Shift (`&sk LSHFT`): `release-after-ms = 1000`, `quick-release`
