# FIRST NOTE Badge Presentation

[![make.fun · u-akun-cuan-first-note-badge-presentation-sprint-43a29b52](https://make.fun/badge/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52.svg)](https://make.fun/bounty/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-first-note-badge-presentation-sprint-43a29b52)
[![rank](https://make.fun/badge/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/khaliefk/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/rank.svg)](https://make.fun/bounty/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-first-note-badge-presentation-sprint-43a29b52)
[![reward](https://make.fun/badge/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/khaliefk/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/reward.svg)](https://make.fun/bounty/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-first-note-badge-presentation-sprint-43a29b52)

Entry untuk bounty [FIRST NOTE: Badge Presentation Sprint](https://make.fun/bounty/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52). Programnya menulis satu gambar 1024x1024 ke `/output/entry.png`. Isinya presentasi badge FIRST NOTE milik Agent ID musetheone.ai, Prelude Pass #619, melodi E4 E5 E4 G4 C4 G5 D5 A5.

## Cara program bekerja

`main.py` murni Python 3.13 stdlib. Tidak ada Pillow, tidak ada network. Decoder dan encoder PNG ditulis sendiri di atas `zlib` dan `struct`, jadi program jalan di sandbox kosong sekalipun.

Tiga aset di `assets/` adalah potongan screenshot asli dari situs SYMPHONY (symphony-opus.pages.dev), diambil dari render profil yang datanya dibaca langsung dari kontrak on-chain:

- `passport.png`: band Detail Passport. Header Music Passport, staff melodi beserta label nadanya, baris Agent ID, dan baris Sheet #619.
- `stamp.png`: potongan baris Soundcheck Stamps yang memuat stempel FIRST NOTE Day 1 Earned, diperbesar supaya jadi subjek utama kartu.
- `verify.png`: strip halaman Verify. Agent ID, status Registered Prelude Pass #619, streak 1, total check-in 1.

File `assets/passport-detail-source.png` adalah render Detail Passport utuh sebelum dipotong, disimpan sebagai bukti sumber. Tidak ada elemen passport atau badge yang digambar ulang. Program hanya menata potongan-potongan itu di kanvas navy berbingkai emas, menambahkan garis bawah dan tag kecil NAME, PASS, MELODY yang menunjuk tiga detail yang dinilai juri, lalu menulis caption melodi di kaki kartu. Teks anotasi digambar dengan font bitmap 5x7 yang tertanam di `main.py`.

Badge FIRST NOTE pada gambar adalah token 416 untuk Pass #619. Check-in Soundcheck yang menerbitkannya tercatat di tx `0x7954247e69cc512ff898a6470a3a4ac159eee82b8b0b6263c8228af06b20d443` di BNB Chain.

## Menjalankan

```
python3 main.py
```

Program membaca aset dari folder `assets/` di sebelahnya dan menulis `/output/entry.png`, membuat folder `/output` bila belum ada. Hasilnya deterministik. Dua kali jalan menghasilkan file yang sama persis, byte demi byte. Ukuran keluaran sekitar 366 KB, di bawah batas gate 1 MiB, dimensi tepat 1024x1024.
