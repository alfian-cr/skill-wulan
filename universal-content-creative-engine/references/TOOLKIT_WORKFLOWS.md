# TOOLKIT & WORKFLOW REFERENCE

Dokumen pendamping untuk Universal Content Creative & Production Engine.

## A. Cara memilih stack produksi

Jangan mulai dari daftar aplikasi. Mulai dari hasil yang ingin dibuat.

1. Definisikan output: gambar, video, animasi 2D/3D, audio, dokumen, atau konten sosial.
2. Definisikan kendala: Android saja atau desktop, koneksi, anggaran, durasi, skill, kebutuhan offline.
3. Pilih satu alat utama dan satu alat cadangan per tahap.
4. Uji satu bagian kecil terlebih dahulu.
5. Baru produksi keseluruhan setelah uji lolos.

### Contoh stack sederhana berbasis ponsel
- Riset: browser + platform analytics.
- Naskah: AI assistant + notes.
- Desain: Canva atau editor gambar yang tersedia.
- Video: CapCut/VN atau layanan video AI yang dapat diakses.
- Audio: perekam ponsel + editor audio.
- Subtitle: editor video atau alat transkripsi.
- Publikasi: aplikasi resmi platform.

### Contoh stack desktop / produksi 3D
- Riset dan naskah: browser + AI assistant.
- Asset 2D: Krita/GIMP/Inkscape.
- 3D: Blender.
- Compositing: Blender compositor atau aplikasi compositing.
- Editing: DaVinci Resolve atau editor setara.
- Audio: Audacity/Reaper atau DAW setara.
- Publikasi: dashboard resmi platform.

Nama aplikasi di atas adalah opsi, bukan jaminan gratis, kompatibilitas, atau ketersediaan. Verifikasi sebelum memilih.

## B. Template brief konten

- Akun:
- Tujuan:
- Audiens:
- Platform:
- Format:
- Durasi:
- Rasio/resolusi:
- Pesan utama:
- Hook:
- Struktur:
- Gaya bahasa:
- Gaya visual:
- Referensi teknik:
- Aset tersedia:
- Alat/perangkat:
- Anggaran:
- Batasan:
- CTA:
- Kriteria sukses:

## C. Template shot list

| Shot | Durasi | Tujuan | Visual/aksi | Kamera | Dialog/VO | Audio | Teks | Transisi | Aset/prompt |
|---|---:|---|---|---|---|---|---|---|---|

## D. Template prompt gambar

Buat [jenis output] untuk akun [nama akun] dengan identitas [ringkasan identitas].
Subjek: [subjek, atribut, pose/aksi].
Lingkungan: [lokasi, properti, kedalaman].
Komposisi: [framing, angle, posisi].
Visual: [medium, gaya, tekstur, palet].
Pencahayaan: [sumber, arah, suasana].
Keluaran: [rasio, resolusi, orientasi].
Kontinuitas: [detail yang harus konsisten].
Hindari: [hal yang dilarang].
Kriteria berhasil: [indikator visual yang dapat diperiksa].

## E. Template prompt video per shot

Buat shot berdurasi [x] detik.
Konteks akun: [identitas].
Subjek dan kondisi awal: [detail].
Aksi berurutan: [awal → perubahan → akhir].
Gerak kamera: [jenis dan lintasan].
Lingkungan: [detail].
Gaya visual dan pencahayaan: [detail].
Audio: [dialog/VO/SFX/ambience atau tanpa audio].
Kontinuitas: [karakter, pakaian, objek, arah gerak].
Jangan: [artefak, perubahan desain, teks/logo tak diinginkan].
Output: [rasio, resolusi, frame rate jika tersedia].

## F. Template evaluasi hasil

- Kesesuaian identitas (1–5):
- Hook/awal (1–5):
- Kejelasan pesan/cerita (1–5):
- Orisinalitas (1–5):
- Visual (1–5):
- Audio (1–5):
- Ritme (1–5):
- Kualitas teknis (1–5):
- Masalah yang terlihat:
- Penyebab yang mungkin:
- Perbaikan prioritas:
- Uji ulang yang diperlukan:

## G. Troubleshooting umum

**Karakter berubah antar-shot**
- Gunakan character sheet dan deskripsi identik.
- Kunci pakaian, proporsi, warna, aksesori, dan detail wajah.
- Kurangi jumlah aksi dalam satu generasi.
- Gunakan image reference/seed/fitur consistency jika tersedia.

**Gerakan video aneh**
- Sederhanakan aksi menjadi satu gerakan utama.
- Nyatakan posisi awal, lintasan, dan posisi akhir.
- Jelaskan gerak kamera terpisah dari gerak subjek.
- Buat shot lebih pendek dan sambungkan saat editing.

**Video terasa datar**
- Periksa variasi ukuran shot, blocking, aksi, perubahan visual, dan ritme.
- Tambahkan cutaway atau insert hanya jika membantu cerita/pesan.
- Hindari gerakan kamera acak yang tidak punya tujuan.

**Subtitle tidak sinkron**
- Gunakan transkrip final.
- Sinkronkan berdasarkan audio hasil akhir, bukan perkiraan naskah.
- Periksa jeda, pemenggalan, ejaan, dan safe area.

**Render gagal atau terlalu berat**
- Turunkan resolusi preview.
- Render per shot/scene.
- Gunakan proxy atau format intermediate jika didukung.
- Periksa ruang penyimpanan, RAM, codec, dan batas aplikasi.

**Hasil AI generik**
- Tambahkan detail identitas akun dan konteks audiens.
- Ganti kata sifat umum dengan aksi, bentuk, komposisi, dan detail terukur.
- Berikan referensi teknik yang relevan.
- Tolak hasil yang tidak sesuai; jangan dipaksakan masuk final.

## H. Checklist sebelum ekspor

- [ ] Identitas akun tepat.
- [ ] Tidak ada aset/karakter akun lain yang tercampur.
- [ ] Tidak menyalin isi referensi.
- [ ] Semua shot tersambung.
- [ ] Tidak ada frame hitam atau glitch.
- [ ] Dialog/VO jelas.
- [ ] Musik/SFX tidak menutupi suara utama.
- [ ] Subtitle sinkron dan terbaca.
- [ ] Rasio dan resolusi benar.
- [ ] Safe area diperiksa.
- [ ] Hak penggunaan aset diperiksa.
- [ ] File ekspor diputar ulang sampai selesai.
