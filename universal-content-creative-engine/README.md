# Universal Content Creative & Production Engine

Skill universal untuk merancang, membuat, mengevaluasi, dan mengembangkan konten berbagai akun atau brand.

## Isi paket
- `SKILL.md` — instruksi utama dan alur kerja skill.
- `references/TOOLKIT_WORKFLOWS.md` — panduan memilih alat, template produksi, dan troubleshooting.

## Cara memasang
1. Ekstrak ZIP.
2. Buka folder `universal-content-creative-engine`.
3. Impor folder skill ke platform AI yang mendukung custom skills/agent skills, atau salin `SKILL.md` ke bagian instruksi/knowledge agent.
4. Sertakan file `references/TOOLKIT_WORKFLOWS.md` sebagai referensi pendamping.
5. Berikan profil akun atau minta agent membaca dokumen profil akun sebelum mulai bekerja.

## Cara memakai
Contoh perintah:
- `FULL_PIPELINE — Buat satu video pendek untuk akun [nama akun]. Baca profil akun dan aset yang tersedia terlebih dahulu.`
- `REVIEW — Audit video ini berdasarkan identitas akun dan beri langkah perbaikan yang bisa dilakukan.`
- `BUILD — Buat storyboard, prompt per shot, daftar alat, dan tutorial produksi untuk konsep ini.`
- `OPTIMIZE — Evaluasi konten yang sudah tayang dan usulkan eksperimen berikutnya.`

## Catatan kompatibilitas
Setiap platform memiliki format skill dan kemampuan tool yang berbeda. Jika platform tidak mendukung folder skill, gunakan `SKILL.md` sebagai instruksi utama dan lampirkan dokumen referensi. Skill tidak otomatis memberi akses ke aplikasi eksternal; agent hanya boleh mengoperasikan alat yang benar-benar tersedia dan diizinkan.
