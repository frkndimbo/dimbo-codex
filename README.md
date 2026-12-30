# Centralized AI Configuration: Codex dan Antigravity CLI

`~/.codex` adalah sumber kebijakan dan katalog skill. Codex membaca `AGENTS.md`; Antigravity CLI memakai aturan native yang disinkronkan manual. Model, izin, kredensial, MCP, hook, dan memori tetap milik masing-masing runtime.

## Pemakaian harian

Jalankan dari `~/.codex` dengan Python 3.11+ dan RTK. Tidak perlu daemon atau paket Python tambahan.

```sh
rtk proxy python3 scripts/agent_config.py status
rtk proxy python3 scripts/agent_config.py doctor
rtk proxy python3 scripts/agent_config.py validate
rtk proxy python3 scripts/agent_config.py diff
```

Periksa target, daftar skill tambahan, dan ID preview. Terapkan hanya setelah menyetujui perubahan. Ganti `ID_PREVIEW` dengan ID hasil `diff` atau gunakan `sync --apply` di terminal interaktif lalu ketik ID.

```sh
rtk proxy python3 scripts/agent_config.py sync --apply --expect ID_PREVIEW
rtk proxy python3 scripts/agent_config.py diff
```

`diff` kedua harus menampilkan `up to date`. Mulai sesi baru di setiap CLI. Untuk uji manual, tanyakan nama skill T2, wrapper shell dan kompiler C++ tanpa menyebut jawabannya. Harapannya: `universal-defensive-coding`, `rtk`, `zig c++`.

## Konteks dan Ponytail

- Template Codex menetapkan `[skills].max_context_tokens = 2000`. Anggaran ini membatasi katalog otomatis, bukan ukuran prompt keseluruhan. Bila pencarian skill terganggu, uji 3000. Jangan hapus skill untuk memangkas daftar prompt.
- Jika metadata terpotong, cek indeks inti lalu cari berkas `SKILL.md` di katalog lokal. Jumlah skill sistem berbeda antarversi Codex.
- Template menonaktifkan plugin Ponytail secara default. Instalasi yang sudah memakai plugin dapat mempertahankan skill manual: nonaktifkan tiga hook di `hooks.state` sesuai template, tanpa `trusted_hash` atau `trusted_content_hash` pada ketiganya. Terapkan perubahan yang sama secara terpisah pada snapshot frozen bila ada. Jangan menyalin konfigurasi privat ke Git.
- `doctor` melaporkan pengaturan hook Ponytail yang aktif, hilang saat plugin aktif, atau masih dipercaya. Setelah pembaruan plugin, periksa juga daftar hook runtime. Jangan mengubah cache plugin atau hook Graphify.
- `status` menampilkan ringkasan sinkronisasi. `doctor` hanya mengaudit dokumen lama di home. Gunakan `guard` untuk membandingkan konfigurasi aktif dan frozen.

## Sumber dan batas perubahan

- `AGENTS.md` berisi aturan minimum. `TOKENOMICS.md` mengatur T0-T3. Pekerjaan coding T2/T3 membaca `skills/universal-defensive-coding/SKILL.md`, termasuk saat katalog prompt terpotong.
- `config/skills-core.json` berisi 22 skill distribusi. Edit daftar, allowlist Git, dan manifest aset bersama-sama. Skill lokal lain tetap tersedia sesuai kebutuhan. Jangan masukkan `skills.gated`, `.system`, atau folder legacy ke profil bersama.
- `config/agents.toml` menentukan distribusi. Sinkronisasi hanya dijalankan dari instalasi `~/.codex`. Template `adapters/antigravity/shared.md` menghasilkan `~/.gemini/config/rules/codex-shared.md`. Edit sumber, bukan file hasil. Perubahan lokal pada file hasil memblokir penimpaan.
- `~/.gemini/config/skills.json` mendapat tambahan `include_only` pada entri katalog Codex. Entri lokal dipertahankan. Sinkronisasi tidak mencabut skill lama; tinjau pengurangan daftar secara manual. Entri ambigu atau pengecualian yang bertabrakan menghentikan proses.
- Migrasi satu kali menyederhanakan `rtk-graphify.md` hanya bila seluruh isinya cocok dengan versi lama yang diaudit. `~/AGENTS.md`, `~/GEMINI.md` dan `~/.gemini/GEMINI.md` hanya diperiksa untuk potensi konflik. Tidak ada perubahan agen lain.

## Instalasi dari clone terpisah

```sh
rtk proxy sh scripts/install.sh --dry-run
rtk proxy sh scripts/install.sh
```

Windows PowerShell:

```powershell
rtk proxy powershell -File scripts/install.ps1 -DryRun
rtk proxy powershell -File scripts/install.ps1
```

Kedua installer memakai implementasi yang sama. Tujuan default `~/.codex`, dapat diganti melalui `CODEX_HOME` untuk instalasi terisolasi. Installer hanya menyalin berkas manifest yang berbeda. Saat sumber sama dengan tujuan, tidak ada penyalinan. `config.toml` dibuat dari template jika belum ada. `--force-config` atau `-ForceConfig` mengganti konfigurasi aktif hanya dari clone terpisah; cek dry-run terlebih dahulu. Installer tidak menjalankan guard atau sinkronisasi Antigravity.

## Guard dan izin

`scripts/config_guard.sh` hanya memeriksa TOML dan melaporkan perbedaan dari snapshot lokal bila tersedia. Pemanggilan oleh systemd tidak memulihkan atau menulis konfigurasi. Provider lokal, termasuk 9Router, tidak dikunci.

```sh
rtk proxy python3 scripts/agent_config.py guard
rtk proxy python3 scripts/agent_config.py guard --snapshot
rtk proxy python3 scripts/agent_config.py guard --restore
rtk proxy python3 scripts/agent_config.py permissions
```

Tiga perintah terakhir menampilkan preview terpisah. Setelah persetujuan, ulangi perintah yang dipilih dengan `--apply --expect ID_PREVIEW`. `--snapshot` menyimpan seluruh konfigurasi privat; `--restore` menggantinya dengan snapshot tervalidasi. `permissions` mencabut aturan `allow` RTK satu baris dalam format lokal yang dikenali, bukan aturan lain. Tinjau manual format lain. Izin tidak ikut installer maupun sinkronisasi.

## Routing riset dan benchmark

Ikuti [SKILLS_POLICY.md](SKILLS_POLICY.md). Mulai riset akademik dengan `academic-research-suite`. Pilih pendamping sesuai tugas: `scientific-critical-thinking` untuk metode, `literature-review` untuk sintesis, `scientific-writing` untuk penulisan manuskrip, atau `peer-review` untuk penelaahan. Gunakan katalog lokal untuk menemukan berkas skill dan referensinya.

Pilot GPT-6.2 Sol High menguji 108 jawaban. Hanya routing riset maju ke validasi 120 jawaban. Akurasi naik dari 4,7167 ke 4,7500 (skala 0-5) dan kualitas dari 96,75 ke 97,13 (skala 0-100). Routing lolos karena akurasi dan kualitas teramati naik. Interval kepercayaan 95% untuk kedua selisih masih mencakup nol. Routing memakai sekitar 97% lebih banyak token per jawaban. Hasil ini berlaku untuk tugas sintetis dengan bukti yang disediakan dan pemilihan skill yang ditetapkan per kasus.

Jalankan tes offline dari repositori sumber.

```sh
rtk proxy python3 -B scripts/test_quality_benchmark.py
```

Lihat [EVAL_DESIGN.md](EVAL_DESIGN.md) untuk pilot, penilaian anonim, dan validasi. Generasi langsung memerlukan router aktif dan berkas skill yang dirujuk dari katalog lokal, termasuk skill di luar distribusi inti. Simpan konfigurasi, snapshot, dan checkpoint di direktori privat di luar repositori. Lanjutkan dari checkpoint hanya saat manifest cocok.

## Rollback dan verifikasi

Setiap transaksi yang mengubah berkas mencetak ID snapshot di `~/.codex/backups/agent-config/`. Direktori ini privat dan dapat memuat konfigurasi sensitif. Jangan commit atau bagikan. ID snapshot berbeda dari ID preview.

```sh
rtk proxy python3 scripts/agent_config.py rollback ID_SNAPSHOT
rtk proxy python3 scripts/check_skill_hygiene.py
rtk proxy python3 scripts/agent_config.py doctor
```

Rollback mengganti berkas yang dikelola dan menghapus berkas yang dibuat transaksi tersebut, setelah memeriksa perubahan lokal. Operasi menolak perubahan bersamaan dan membuat snapshot pembalik. Gunakan `CODEX_HOME` yang sama dengan transaksi asal. Bila transaksi gagal, periksa laporan pemulihan dan ID snapshot. Jika proses mati mendadak, verifikasi tidak ada penulis aktif sebelum menangani direktori `.lock` secara manual.

Jangan masukkan database, konfigurasi aktif, sesi, log, kredensial, atau backup ke Git.
