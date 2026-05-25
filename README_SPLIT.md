# Pemisahan Neo AI dan ByteHunter

## Tujuan

- `Neo AI` digunakan untuk `zenthralix-sys` sebagai asisten lokal / eksekusi komputer.
- `ByteHunter` digunakan untuk `zenthralix-lab` sebagai toolkit keamanan siber / audit.

## Struktur

- `setup-desktop.sh` → Neo AI desktop / daemon setup
- `/media/zenthralix/zenthralix-lab/bytehunter/setup-bytehunter.sh` → ByteHunter lab setup

## Cara deploy

### Untuk zenthralix-sys (Linux Mint)

```bash
cd ~/neo-ai
bash deploy_zenthralix_sys.sh
```

### Untuk zenthralix-lab

```bash
cd ~/neo-ai
bash deploy_zenthralix_lab.sh
```

## Rekomendasi penggunaan

- Jalankan `Neo AI` di mesin atau lingkungan utama yang digunakan sebagai sistem operasi Linux Mint.
- Jalankan `ByteHunter` di lab terpisah, atau di VM/host dengan akses terbatas untuk tugas keamanan siber.

## Keamanan

- Pisahkan data, environment, dan izin.
- Jangan campur `Neo AI` dengan `ByteHunter` pada satu mesin yang sama kecuali memang tujuannya untuk integrasi khusus.
- Gunakan `Neo AI` untuk automasi desktop/local, dan `ByteHunter` untuk pemeriksaan jaringan, testing, dan analisis.
