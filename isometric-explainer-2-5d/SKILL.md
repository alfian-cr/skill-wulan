---
name: isometric-explainer-2-5d
description: Membuat video penjelasan vertikal 9:16 dengan gaya kartun isometrik 2.5D, yaitu kota atau lingkungan kecil dilihat dari atas miring, bangunan dengan bentuk membulat dan warna lembut, serta potongan penampang (cutaway) untuk menunjukkan bagian dalam atau bawah tanah. Gunakan setiap kali pengguna meminta animasi isometrik, gaya diorama, kartun 2.5D, video edukasi bergaya kota kecil, penjelasan dengan potongan bawah tanah, atau video lirik/edukasi bergaya seperti video TikTok edukasi Indonesia, bahkan jika pengguna tidak menyebut kata "isometrik" atau "2.5D" secara langsung.
---

# Isometric Explainer 2.5D

Skill ini membuat video penjelasan pendek (30–90 detik) dalam format vertikal 9:16 dengan gaya kartun isometrik. Kamera tetap berada di sudut miring tetap, objek dibuat sebagai model 3D sederhana yang terlihat datar tapi punya kedalaman, dan penjelasan disampaikan lewat teks bawah yang berganti per kalimat.

## Ciri visual yang harus dipertahankan

- **Sudut pandang**: proyeksi ortografis atau perspektif sangat kecil, dilihat dari atas dengan sudut sekitar 30–35° dari horizontal dan rotasi sekitar 45°. Tidak ada perspektif dramatis.
- **Bentuk**: bangunan dan benda berbentuk blok dengan sudut membulat, atap miring, jendela sederhana, pohon bulat, dan jalan aspal dengan garis putih. Warna cerah tapi tidak neon: merah bata, kuning krem, hijau rumput, biru air, abu-abu aspal.
- **Pencahayaan**: satu sumber cahaya dari kiri atas dengan bayangan lembut. Saat malam, jendela dan lampu jalan menyala hangat.
- **Penampang (cutaway)**: untuk menjelaskan bagian dalam atau bawah tanah, dinding atau tanah dipotong, dan lapisan tanah atau pipa terlihat jelas. Gunakan warna tanah cokelat berbintik untuk lapisan bawah.
- **Karakter**: orang kecil dengan kepala bulat, tubuh sederhana, dan ekspresi minimal. Jumlahnya 1–4 per adegan.
- **Label pengukuran**: garis panah putih bertuliskan jarak, misalnya "10 M", diletakkan di tepi lahan.
- **Teks bawah**: teks putih tebal dengan outline tipis, ditempatkan di sepertiga bawah layar. Kata kunci diberi warna kuning. Satu kalimat tampil 1,5–3 detik.
- **Gerakan kamera**: pan perlahan sepanjang jalan atau geser ke samping untuk berpindah lokasi. Tidak ada zoom cepat.

## Alur kerja

1. **Pecah naskah menjadi adegan.** Setiap adegan punya satu ide utama dan satu lokasi. Tulis daftar: nomor adegan, lokasi, objek utama, kalimat narasi, dan kata kunci yang diberi warna kuning.
2. **Tentukan lokasi dan skala.** Gunakan kota kecil dengan rumah, jalan, lahan, dan sungai. Untuk bagian dalam, gunakan potongan penampang. Tetapkan skala sebelum menggambar, misalnya 1 unit = 1 meter, agar label jarak akurat.
3. **Bangun scene.** Buat model dasar dengan blok dan bentuk sederhana. Gunakan kamera ortografis di sudut miring tetap. Simpan warna dalam variabel supaya konsisten antar adegan.
4. **Animasikan.** Tambahkan gerakan sederhana: karakter berjalan atau menunjuk, panah label muncul, lapisan tanah terbuka, atau air mengalir lewat pipa. Setiap gerakan harus selesai dalam 1–3 detik.
5. **Pasang teks dan narasi.** Waktu tampil teks harus mengikuti narasi. Kata kunci berwarna kuning sesuai daftar di langkah 1.
6. **Render dan rakit.** Render frame dengan Chrome headless atau three.js, lalu gabungkan dengan ffmpeg ke MP4 1080x1920, 30 fps. Tambahkan audio narasi jika ada.

## Format output

- Resolusi 1080x1920 (9:16), 30 fps, MP4 H.264.
- Simpan file akhir di `/mnt/user-data/outputs/` dan panggil `present_files`.
- Berikan ringkasan singkat: jumlah adegan, durasi, dan asumsi yang dibuat (misalnya skala atau jumlah karakter).

## Batasan

- Jangan menyalin karakter, bangunan, logo, atau identitas kreator tertentu dari video referensi. Gunakan gaya visual saja.
- Jangan menampilkan watermark platform atau nama akun dari video lain.
- Teks harus dalam bahasa yang diminta pengguna. Jika tidak disebutkan, gunakan Bahasa Indonesia.

## Animation Engine v2 (Narration-Locked Storytelling)

Untuk mencegah animasi melenceng dari narasi atau kamera menyorot aktivitas yang berbeda, gunakan pipeline terintegrasi di folder `engine/`:

1. **Storyboard Mapping (`engine/storyboard_compiler.py`)**: petakan setiap kalimat narasi menjadi satu beat visual lengkap (`character_id`, `verb`, `target_prop_id`, `expression`, `reaction_cue`, `camera.framing`, `cut_reason`).
2. **Action Synchronization**: setiap aksi karakter dikunci pada jendela `[action_start_sec, action_peak_sec, action_end_sec]` di dalam rentang waktu kalimat narasi yang sama.
3. **Camera Direction**: kamera otomatis mengunci `focus_character_id` (dan `focus_prop_id` saat interaksi objek), tidak boleh bergerak acak meninggalkan aksi utama.
4. **Character Animation (`engine/renderer.html`)**: karakter berartikulasi dengan gerakan tubuh, ekspresi wajah dinamis, gestur tangan, siklus jalan dengan bayangan kontak di tanah (`ground_z`), interaksi objek yang menempel di tangan, dan reaksi visual.
5. **Scene Continuity**: posisi karakter, properti, status pintu/pipa, lokasi, dan pencahayaan dilacak terus-menerus di `continuity_start` dan `continuity_end` antarbeat.
6. **Story-Driven Editing**: perpindahan adegan menggunakan `transition_in` yang beralasan (`hard_cut_on_action`, `match_pan`, `cutaway_reveal`, `reaction_cut`, `dissolve_time_skip`) mengikuti alur cerita dan VO.
7. **Automatic Pre-Render Validation (`engine/validator.py`)**: jalankan pemeriksaan otomatis sebelum render final. Jika ada kesalahan kritis (aksi pasif, kamera tidak fokus pada karakter aktif, teleportasi, atau aksi keluar timeline), render diblokir.

### Perintah Eksekusi

```bash
python3 isometric-explainer-2-5d/engine/storyboard_compiler.py <story.json> -o <timeline.json>
python3 isometric-explainer-2-5d/engine/validator.py <timeline.json> --report-md <report.md>
python3 isometric-explainer-2-5d/engine/render.py <timeline.json> -o <out_dir> --width 540 --height 960 --fps 15
```

Untuk render final vertikal 9:16: gunakan `--width 1080 --height 1920 --fps 30`. Gunakan `--debug` saat QA untuk menampilkan overlay beat, aksi, dan titik fokus kamera.

