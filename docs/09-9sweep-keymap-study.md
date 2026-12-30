# Kajian Ergonomi dan Evaluasi Matematis Keymap `9sweep` (36-Key Split) untuk Pengetikan Prosa Bilingual dan *Vibe Coding*

**Penulis:** Madnaen (Proyek `9sweep`)  
**Tanggal:** 2026-12-31  
**Versi Studi:** 1.0.0  
**Artefak Reproduksibilitas:** [analyze_keymap.py](file:///Users/mac/Developer/OpenSource/naen-sweep/research/analyze_keymap.py), [prompts_benchmark.txt](file:///Users/mac/Developer/OpenSource/naen-sweep/research/prompts_benchmark.txt), [results.json](file:///Users/mac/Developer/OpenSource/naen-sweep/research/results.json)  
**Hardware Target:** [Chocofi](https://github.com/pashutk/chocofi) (36 tombol: 3x5 + 3 *thumb* per sisi, Kailh Choc v1)

---

## Abstrak

Mayoritas rancangan keymap 36 tombol di komunitas keyboard split dioptimalkan untuk penulisan sintaks kode sumber (`{ } [ ] = ; < >`). Pada praktik kerja *vibe coding* (pengembangan perangkat lunak berbasis instruksi bahasa alami ke asisten AI), beban ketikan justru didominasi oleh prosa kalimat Bahasa Indonesia campur Inggris. Studi kuantitatif ini mengevaluasi **6 variasi layout huruf dasar** (`QWERTY_std`, `QWERTY_vibe`, `Colemak_DH_std`, `Colemak_DH_vibe`, `Dvorak_30`, dan `Workman_std`) menggunakan **2 korpus transparan** (`48.757` karakter dokumentasi teknis proyek dan `2.635` karakter *prompt* percakapan) serta **3 model biaya ergonomi** untuk uji sensitivitas. Hasil menunjukkan bahwa tanda baca prosa muncul **`56,6x` lebih sering** dibanding tanda baca sintaks kode pada korpus dokumentasi proyek (`54,29` vs `0,96` per `1.000` karakter) dan `26,19` vs `0,00` pada korpus *prompt*. Modifikasi tunggal *mod-morph* pada tombol kelingking kanan (`:` sebagai *tap*, `;` sebagai *Shift+tap*) menurunkan *layer trips* sebesar **`6,4%`** (dokumentasi) hingga **`22,9%`** (*prompt*). Pada evaluasi *effort*, `Colemak-DH` unggul konsisten di seluruh 3 model biaya (**`-16,9%` s.d. `-17,7%`** dibanding `QWERTY`), menurunkan *Same-Finger Bigram* (**`SFB`**) lebih dari **`82%`**, dan memangkas *scissor bigram* **`63,9%` s.d. `76,3%`**. Studi ini juga mencatat temuan negatif secara jujur: `Colemak-DH` menaikkan *Same-Finger Skipgram* (**`SFS`**) menjadi `11,54%-12,52%` serta *trigram redirect* menjadi `12,87%-15,69%`, sementara `Dvorak_30` unggul pada *alternation* (`69,4%-71,1%`) namun membebani kelingking hingga `26,9%`. Berdasarkan hasil tersebut, spesifikasi **`9sweep Vibe v1.0`** menetapkan strategi dual-base: `QWERTY_vibe` pada Layer `0` (transisi hari pertama tanpa biaya adaptasi) dan `Colemak_DH_vibe` pada Layer `1` (target efisiensi jangka panjang), dengan aturan *cross-hand layer hold*.

---

## 1. Pendahuluan

Desain keyboard split minimalis 36 tombol memindahkan angka, navigasi, dan sebagian tanda baca dari baris fisik khusus ke *layer* perangkat lunak. Konsekuensinya, efisiensi ergonomi tidak lagi hanya ditentukan oleh urutan huruf alfabet, melainkan oleh:

1. Distribusi karakter nyata sesuai jenis pekerjaan pengguna.
2. Kemampuan menekan tanda baca dominan langsung di *base layer* untuk menekan frekuensi perpindahan *layer* (*layer trips*).
3. Beban statis dan dinamis antar jari (*Same-Finger Bigram*, *skipgram*, *lateral stretch*, *scissor*, dan beban kelingking).
4. Kepatuhan terhadap prinsip *cross-hand hold* (jempol penahan *layer* berseberangan tangan dengan area ketik utama).

Bagi pengguna yang berfokus pada pengetikan kalimat dan *vibe coding* dalam Bahasa Indonesia dan Inggris, asumsi desain layout *coder* tradisional tidak selalu valid. Studi ini menyusun kerangka evaluasi matematis terbuka yang dapat dijalankan ulang oleh siapa pun di repositori `9sweep`.

---

## 2. Metodologi dan Korpus

### 2.1 Korpus Evaluasi

Dua korpus diuji secara terpisah untuk menghindari bias tunggal:

| Korpus | Sumber | Total Karakter | Non-Spasi | Huruf | Spasi | Angka | Rerata Panjang Kata |
|---|---|---:|---:|---:|---:|---:|---:|
| **Korpus A (`RepoProse`)** | Gabungan `docs/*.md` (kecuali dokumen ini), `README.md`, dan `cad/keycaps/9sweep-v2/README.md` | `48.757` | `41.054` | `73,16%` | `15,80%` | `3,37%` | `5,24` |
| **Korpus B (`Prompts`)** | [prompts_benchmark.txt](file:///Users/mac/Developer/OpenSource/naen-sweep/research/prompts_benchmark.txt) (30 kalimat *prompt* *vibe coding* ID + EN) | `2.635` | `2.259` | `82,81%` | `14,27%` | `0,30%` | `5,31` |

Pra-pemrosesan Korpus A menghapus blok kode berpagar (*fenced code blocks*), URL (`http/https/file`), serta karakter pemisah tabel Markdown agar representasi teks tetap berupa prosa teknis nyata. Korpus A sengaja mengecualikan berkas studi ini untuk mencegah *circular feedback*.

### 2.2 Layout yang Dibandingkan

Enam konfigurasi matriks `3x5` (15 tombol kiri + 15 tombol kanan) dievaluasi:

1. **`QWERTY_std`**: tata letak standar US (`;` di `R1C4` kanan).
2. **`QWERTY_vibe`**: *mod-morph* pada `R1C4` kanan (*tap* = `:`, *Shift+tap* = `;`).
3. **`Colemak_DH_std`**: tata letak Colemak-DH standar (`;` di `R1C4` kanan).
4. **`Colemak_DH_vibe`**: Colemak-DH dengan *mod-morph* `:` / `;` di `R1C4` kanan.
5. **`Dvorak_30`**: adaptasi Dvorak 30-key (`' , .` di baris atas kiri).
6. **`Workman_std`**: tata letak Workman standar (`;` di `R1C4` kanan).

Pada seluruh layout selain `Dvorak_30`, karakter `?` dihitung sebagai akses *native* melalui `Shift + /`.

### 2.3 Model Biaya Ergonomi (Uji Sensitivitas)

Untuk menghindari kesimpulan yang hanya bergantung pada satu tabel bobot subjektif, studi ini menghitung skor biaya per tombol pada 3 model berbeda (indeks `[baris 0..2][kolom anatomis 0(kelingking)..4(telunjuk dalam)]`, semakin rendah semakin ringan):

- **`M1_standard_3x5`** (referensi *column-staggered* umum):
  - `R0`: `[3.0, 2.2, 1.8, 2.0, 2.8]`
  - `R1`: `[1.6, 1.2, 1.0, 1.0, 1.9]`
  - `R2`: `[2.8, 2.4, 2.2, 1.9, 3.2]`
- **`M2_choc_pinky_penalty`** (penalti lebih berat untuk kelingking pada *switch low-profile*):
  - `R0`: `[4.2, 2.5, 1.7, 1.9, 3.0]`
  - `R1`: `[2.1, 1.2, 1.0, 1.0, 2.0]`
  - `R2`: `[3.8, 2.8, 2.1, 1.8, 3.5]`
- **`M3_row_weighted_control`** (kontrol sederhana berbasis baris saja tanpa bias jari):
  - `R0`: `[2.0, 2.0, 2.0, 2.0, 2.0]`
  - `R1`: `[1.0, 1.0, 1.0, 1.0, 1.0]`
  - `R2`: `[2.2, 2.2, 2.2, 2.2, 2.2]`

---

## 3. Formulasi Matematis Metrik

Diberikan barisan tombol terpetakan dalam satu kata $k_1, k_2, \dots, k_n$ (batas kata diputus oleh spasi, *newline*, atau karakter non-base agar transisi lintas kata tidak salah dihitung sebagai *roll*):

1. **Rerata Effort ($E_m$):**
   $$E_m = \frac{1}{H} \sum_{i=1}^{H} C_m(r_i, e_i)$$
   dengan $H$ jumlah tombol terpetakan dan $C_m(r_i, e_i)$ biaya model $m$ pada baris $r_i$ dan kolom anatomis $e_i$.

2. **Same-Finger Bigram ($\text{SFB}$):**
   $$\text{SFB} = \frac{1}{N_{bg}} \sum_{i=1}^{N_{bg}} \mathbb{I}\big(s_i = s_{i+1} \land f_i = f_{i+1} \land (r_i, e_i) \neq (r_{i+1}, e_{i+1})\big)$$

3. **Same-Finger Skipgram ($\text{SFS}$):**
   $$\text{SFS} = \frac{1}{N_{sfs}} \sum_{i=1}^{N_{sfs}} \mathbb{I}\big(s_i = s_{i+2} \land f_i = f_{i+2} \land (r_i, e_i) \neq (r_{i+2}, e_{i+2})\big)$$

4. **Lateral Stretch Bigram ($\text{LSB}$):** pasangan berurutan pada tangan yang sama antara jari tengah (`f=2`) dan kolom telunjuk dalam (`e=4`).

5. **Scissor Bigram:** pasangan berurutan pada tangan yang sama dengan jari bertetangga ($|f_i - f_{i+1}| = 1$) dan lompatan baris penuh ($|r_i - r_{i+1}| = 2$).

6. **Hand Alternation ($\text{Alt}$):** proporsi bigram dengan $s_i \neq s_{i+1}$.

7. **Inward vs Outward Roll:** pasangan beda jari pada tangan yang sama; *inward* jika bergerak menuju jari telunjuk ($f_{i+1} > f_i$ dengan indeks kelingking $=0$ hingga telunjuk $=3$), *outward* sebaliknya.

8. **Trigram Redirect ($\text{Red}$):** tiga tombol berurutan pada tangan yang sama yang membalik arah horizontal: $(e_{i+1}-e_i)(e_{i+2}-e_{i+1}) < 0$.

9. **Layer Trips per 1.000 karakter:**
   $$\text{Trips}_{1k} = \frac{|\{c \notin (\text{Base} \cup \text{ShiftedNative} \cup \{\text{spasi}, \backslash n\})\}|}{T} \times 1000$$

---

## 4. Hasil Kuantitatif

### 4.1 Distribusi Tanda Baca dan Bigram Bahasa Indonesia + Inggris

| Kategori | Korpus A (`RepoProse`, /1k) | Korpus B (`Prompts`, /1k) |
|---|---:|---:|
| **Tanda baca prosa** (`. , ? ! : ' " - /`) | **`54,29`** | **`26,19`** |
| **Tanda baca kode** (`; = { } [ ] < > _`) | **`0,96`** | **`0,00`** |
| Titik `.` | `12,31` | `9,87` |
| Koma `,` | `9,27` | `9,87` |
| Tanda tanya `?` | `0,06` | **`3,80`** |
| Titik dua `:` | **`5,27`** | **`1,14`** |
| Titik koma `;` | **`0,29`** | **`0,00`** |
| Tanda hubung `-` | **`20,37`** | `0,76` |
| Garis miring `/` | `6,38` | `0,76` |
| Kurung `(` / `)` | `8,82` / `8,31` | `0,00` / `0,00` |

**Top 10 bigram huruf:**
- **Korpus A:** `an (950)`, `er (643)`, `ng (518)`, `ar (513)`, `ka (466)`, `ta (459)`, `si (431)`, `at (428)`, `as (428)`, `in (413)`.
- **Korpus B:** `an (108)`, `ng (56)`, `ka (44)`, `in (35)`, `ba (31)`, `pa (31)`, `ma (29)`, `ta (29)`, `da (29)`, `ak (29)`.

Huruf vokal dan konsonan paling dominan pada *prompt* percakapan (`a: 15,37%`, `n: 7,67%`, `i: 6,38%`, `e: 6,03%`, `t: 4,82%`, `s: 4,33%`, `r: 3,26%`) tepat menempati *home row* **`Colemak-DH`** (`A R S T` kiri, `N E I O` kanan).

### 4.2 Perbandingan Layout: Korpus A (`RepoProse`, `48.757` karakter)

| Layout | `M1` | `M2` | `M3` | `SFB%` | `SFS%` | `LSB%` | `Scis%` | `Alt%` | `InR%` | `Red%` | `L/R%` | `Trip/1k` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `QWERTY_std` | `1,976` | `2,130` | `1,684` | `7,67` | `9,24` | `5,40` | `4,51` | `52,66` | `19,05` | `14,20` | `54,0/46,0` | `82,10` |
| `QWERTY_vibe` | `1,974` | `2,129` | `1,680` | `7,64` | `9,20` | `5,38` | `4,49` | `52,72` | `18,96` | `14,17` | `53,7/46,3` | **`76,83`** |
| `Colemak_DH_std` | **`1,643`** | **`1,757`** | **`1,397`** | **`1,36`** | `11,54` | `4,82` | `1,63` | `55,49` | `21,36` | `15,69` | **`49,2/50,8`** | `82,10` |
| `Colemak_DH_vibe` | `1,652` | `1,773` | `1,401` | **`1,36`** | `11,51` | `4,80` | `1,63` | `55,43` | `21,26` | `15,67` | `48,9/51,1` | **`76,83`** |
| `Dvorak_30` | `1,719` | `1,888` | `1,416` | `4,32` | **`8,07`** | **`1,63`** | **`0,50`** | **`71,05`** | `12,59` | **`4,60`** | `50,0/50,0` | `76,67` |
| `Workman_std` | `1,698` | `1,837` | `1,473` | `2,64` | `8,81` | `3,86` | `2,36` | `55,17` | **`21,60`** | `15,30` | `50,2/49,8` | `82,10` |

**Distribusi baris `[R0, R1, R2]%`, distribusi jari, rasio *inward/outward roll*, dan SFB teratas:**
- `QWERTY_vibe`: `R=[42.7, 36.2, 21.1]`, `F=[P:17.6, R:17.4, M:28.5, I:36.4]`, `in/out=0.98`, SFB: `de (226), un (211), ol (211), ce (184)`
- `Colemak_DH_vibe`: `R=[18.7, 63.5, 17.9]`, `F=[P:18.6, R:17.8, M:23.6, I:40.0]`, `in/out=1.03`, SFB: `mk (60), cs (40), e, (35), i. (20)`
- `Dvorak_30`: `R=[25.5, 61.1, 13.4]`, `F=[P:22.2, R:19.8, M:21.6, I:36.5]`, `in/out=1.18`, SFB: `ik (152), mb (131), uk (119), pi (98)`
- `Workman_std`: `R=[22.9, 56.8, 20.3]`, `F=[P:20.8, R:20.0, M:25.7, I:33.5]`, `in/out=1.12`, SFB: `po (110), op (76), cb (69), rm (68)`

### 4.3 Perbandingan Layout: Korpus B (`Prompts`, `2.635` karakter)

| Layout | `M1` | `M2` | `M3` | `SFB%` | `SFS%` | `LSB%` | `Scis%` | `Alt%` | `InR%` | `Red%` | `L/R%` | `Trip/1k` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `QWERTY_std` | `1,977` | `2,153` | `1,615` | `7,28` | **`8,86`** | `5,96` | `4,38` | `57,22` | `17,78` | `9,99` | `53,3/46,7` | `4,93` |
| `QWERTY_vibe` | `1,977` | `2,153` | `1,614` | `7,26` | **`8,84`** | `5,95` | `4,37` | `57,24` | `17,75` | `9,96` | `53,2/46,8` | **`3,80`** |
| `Colemak_DH_std` | **`1,641`** | **`1,771`** | **`1,362`** | **`1,09`** | `12,52` | `4,65` | `1,04` | `60,72` | `18,11` | `12,87` | **`49,5/50,5`** | `4,93` |
| `Colemak_DH_vibe` | `1,643` | `1,774` | `1,363` | **`1,09`** | `12,49` | `4,64` | `1,04` | `60,73` | `18,08` | `12,84` | `49,4/50,6` | **`3,80`** |
| `Dvorak_30` | `1,691` | `1,872` | `1,362` | `4,65` | `9,58` | **`0,55`** | **`0,16`** | **`69,39`** | `13,20` | **`6,55`** | `53,7/46,3` | `3,80` |
| `Workman_std` | `1,689` | `1,855` | `1,403` | `1,81` | `11,95` | `3,56` | `2,63` | `58,97` | **`19,37`** | `15,40` | `51,5/48,5` | `4,93` |

**Distribusi baris `[R0, R1, R2]%`, distribusi jari, dan SFB teratas:**
- `QWERTY_vibe`: `R=[37.3, 42.6, 20.1]`, `F=[P:21.8, R:13.4, M:25.9, I:38.9]`, SFB: `ik (16), de (13), ny (12), ol (11)`
- `Colemak_DH_vibe`: `R=[18.3, 66.7, 15.0]`, `F=[P:21.6, R:14.4, M:20.0, I:44.0]`, SFB: `nk (3), i. (3), nj (2), hk (2)`
- `Dvorak_30`: `R=[20.0, 66.5, 13.5]`, `F=[P:26.9, R:17.5, M:16.7, I:38.9]`, SFB: `ik (16), ku (12), mb (8), ki (7)`
- `Workman_std`: `R=[20.8, 63.0, 16.2]`, `F=[P:25.8, R:16.6, M:22.6, I:34.9]`, SFB: `ny (12), po (6), op (3), nk (3)`

---

## 5. Analisis Sensitivitas dan *Trade-Off* (Termasuk Temuan Negatif)

1. **Konsistensi Lintas Model Biaya:** `Colemak_DH` menempati peringkat **#1** untuk *effort* di **seluruh 6 kombinasi (2 korpus x 3 model biaya)**. Peningkatan berkisar **`-15,7%` hingga `-17,7%`** terhadap `QWERTY`, membuktikan hasil tidak artifisial akibat bobot `M1`.
2. **Alasan Utama Kalahnya `QWERTY` pada Bahasa Indonesia:** pada `QWERTY`, pasangan huruf berfrekuensi tinggi seperti `de`, `un`, `ol`, `ik`, dan `ny` memaksa satu jari melompat antar baris, menghasilkan `SFB` `7,26%-7,64%` serta penumpukan ketikan di baris atas `R0` (`37,3%-42,7%`).
3. **Temuan Negatif pada `Colemak_DH`:**
   - `SFS` (**skipgram**) **lebih buruk** dari `QWERTY` (`11,51%` vs `9,20%` di Korpus A; `12,49%` vs `8,84%` di Korpus B).
   - `Redirect` sedikit **lebih tinggi** (`15,67%` vs `14,17%` di Korpus A; `12,84%` vs `9,96%` di Korpus B).
   - Beban telunjuk meningkat (`40,0%-44,0%` vs `36,4%-38,9%`), meski ini terkompensasi karena telunjuk adalah jari terkuat.
4. **Mengapa `Dvorak_30` Tidak Dipilih meski `Alt%` dan `Redirect%` Terbaik:** beban kelingking melonjak ke **`22,2%-26,9%`** dan `SFB` Bahasa Indonesia tetap tinggi (`4,32%-4,65%`, terutama `ik`, `ku`, `mb`, `uk`).
5. **Dampak *Mod-Morph* `:` / `;`:** hanya memindahkan satu tombol berfrekuensi rendah (`;` = `0,00-0,29 /1k`) ke lapisan *Shift*, tetapi memangkas `Trip/1k` sebesar **`5,27`** (Korpus A) dan **`1,13`** (Korpus B, **`-22,9%`**).

---

## 6. Spesifikasi Keputusan Desain: `9sweep Vibe v1.0`

Berdasarkan data kuantitatif di atas, `9sweep` mengadopsi arsitektur **dual-base, *no-HRM*, dan *cross-hand layer hold***:

### 6.1 Pemetaan Tombol Jempol (Selaras Simbol Fisik `-` / `9` / `^`)

| Sisi | ID Fisik | Simbol Keycap | Tap | Hold | Zona Utama Saat Ditahan |
|---|---|---|---|---|---|
| Kiri | `LT0` | `-` | `ESC` | `SYM` | Kanan (`- _ ( ) ' " = + { } [ ]`) |
| Kiri | `LT1` | `9` | `SPC` | `NAV` | Kanan (*inverted-T* `I/J/K/L`) + Mod Mac di kiri |
| Kiri | `LT2` | `^` | `TAB` | `One-Shot SHFT` | Kapital awal kalimat tanpa menahan jari |
| Kanan | `RT2` | `^` | `BSPC` | `NUM` | Kiri (`7 8 9 / 4 5 6 / 1 2 3`, `0` di `LT1`) |
| Kanan | `RT1` | `9` | `ENT` *(kirim)* | `One-Shot SHFT` | Enter & kapital cepat |
| Kanan | `RT0` | `-` | `DEL` | `FN` | Kiri (`F1-F12`, BT, `TG CLMK`, `TG GAME`, `AI/Voice`) |

### 6.2 Penyesuaian Khusus *Vibe Coding*

- **`R1C4` Kanan (`mod-morph`):** *tap* = `:`, *Shift+tap* = `;`.
- **Simbol *Technical Prose* di `SYM`:** mengingat `-` (`20,37 /1k`) dan `( )` (`8,82 / 8,31 /1k`) sangat dominan pada dokumentasi Markdown, ketiganya wajib duduk di baris tengah (`R1`) tangan kanan saat `LT0` ditahan.
- **Combo Aman (`timeout-ms = 32`, `require-prior-idle-ms = 120`):**
  - `Q + W` = `ESC`
  - `U + I` = `TAB`
  - `J + K` = `Option + BSPC` (hapus 1 kata penuh saat revisi *prompt*)
  - `K + L` = `Shift + Enter` (baris baru di *chat* AI tanpa mengirim *prompt*)
  - `F + J` = `Caps Word`
- **Dual-Base & Mode `GAME`:** Layer `0` memakai `QWERTY_vibe` (siap kerja hari ke-1), Layer `1` memakai `Colemak_DH_vibe` (peningkatan ergonomi terukur), dan Layer `6` (`GAME`) mematikan seluruh *combo* serta *tap-hold*.

---

## 7. Keterbatasan Studi

1. **Ukuran Korpus B:** sampel *prompt* percakapan baru berisi `2.635` karakter; meskipun tren utamanya sejajar penuh dengan Korpus A (`48.757` karakter), uji jangka panjang menggunakan log ketikan pribadi yang dianonimkan (via aplikasi pendamping `WanGUI`) akan meningkatkan kekuatan statistik.
2. **Bobot Ergonomi Bersifat Heuristik:** `M1` dan `M2` memodelkan struktur *column-staggered* 3x5 secara umum, bukan hasil elektromiografi (EMG) atau pengukuran antropometri jari spesifik.
3. **Tidak Memodelkan *Tap-Hold Latency*:** studi ini fokus pada distribusi *base layer* dan geometri jari; tuning `tapping-term-ms` serta `require-prior-idle-ms` harus divalidasi secara empiris pada hardware fisik `9sweep`.

---

## 8. Reproduksibilitas

Siapa pun dapat memverifikasi seluruh angka pada dokumen ini dengan menjalankan:

```bash
python3 research/analyze_keymap.py
```

Skrip hanya memakai pustaka standar Python 3 (`collections`, `dataclasses`, `json`, `pathlib`, `re`) dan menghasilkan ulang berkas [results.json](file:///Users/mac/Developer/OpenSource/naen-sweep/research/results.json).

---

## 9. Referensi

1. `pashutk/chocofi` - 36-key split ergonomic keyboard PCB & case.
2. `braindefender/KLP-Lame-Keycaps` - sculpted low-profile Choc v1 keycap geometry.
3. `Miryoku` (`manna-harbour/miryoku`) - prinsip *cross-hand layer* dan struktur *numpad/navigation*.
4. `Colemak-DH` (`ColemakMods/mod-dh`) - reduksi *lateral stretch* kolom telunjuk tengah pada layout Colemak.
5. `Seniply` (`stevep99/seniply`) - struktur 34/36-key layer jempol tanpa *Home Row Mods*.
6. `Callum` (`callum-oakley/qmk_firmware`) - pola *One-Shot Modifiers* pada layer navigasi/simbol.
7. `08-wangui-configurator-roadmap.md` - rencana pengumpulan telemetri lokal (*heatmap* & *auto-tuner*) pada aplikasi `WanGUI`.
