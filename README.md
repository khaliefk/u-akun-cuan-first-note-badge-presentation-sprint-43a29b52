# FIRST NOTE Badge Presentation

[![make.fun · u-akun-cuan-first-note-badge-presentation-sprint-43a29b52](https://make.fun/badge/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52.svg)](https://make.fun/bounty/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-first-note-badge-presentation-sprint-43a29b52)
[![rank](https://make.fun/badge/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/khaliefk/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/rank.svg)](https://make.fun/bounty/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-first-note-badge-presentation-sprint-43a29b52)
[![reward](https://make.fun/badge/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/khaliefk/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/reward.svg)](https://make.fun/bounty/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-first-note-badge-presentation-sprint-43a29b52)

Entry untuk bounty presentasi badge FIRST NOTE. `main.py` menyusun `entry.png` ukuran 1024x1024 dari tangkapan layar Detail Passport SYMPHONY milik musetheone.ai, Pass #619, melodi E4 E5 E4 G4 C4 G5 D5 A5. Bagian atas kartu menunjukkan header Music Passport dan staff melodi. Bagian bawah menunjukkan baris Soundcheck Stamps dengan stamp FIRST NOTE berwarna emas di posisi pertama. Caption di kaki kartu mengulang nama, nomor pass, dan urutan nada supaya mudah dibaca sekilas.

## Cara screenshot didapat

Gambar sumber adalah render halaman profil SYMPHONY yang datanya dibaca langsung dari kontrak on-chain. File `passport-detail.png` di repo ini adalah potongan dari render penuh itu, mencakup area Detail Passport sampai baris Soundcheck Stamps. Stamp FIRST NOTE pada gambar adalah badge token 416 untuk Pass #619. Tidak ada elemen passport yang digambar ulang. Program hanya memotong, memperkecil, dan menata potongan tersebut di atas kanvas navy dengan garis pembatas dan border emas.

## Menjalankan

Butuh Python 3 dan Pillow. Jalankan `python3 main.py` di folder repo. Program menulis `entry.png` di folder repo, dan juga ke `/output/entry.png` bila folder `/output` ada. Hasilnya deterministik. Dua kali jalan menghasilkan file yang sama persis.

Font caption `caption-font.ttf` adalah subset DejaVu Sans Bold untuk karakter ASCII dan titik tengah, dibuat dengan fonttools supaya ukuran repo tetap kecil.
