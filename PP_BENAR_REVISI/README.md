# Sistem prediksi risiko hotspot Sumatera

Sistem web satu halaman (Flask) untuk memprediksi kelas risiko aktivitas hotspot harian (Low/Medium/High) per provinsi
pada horizon 1, 3, dan 7 hari memakai model XGBoost. Kelas ditentukan dari jumlah hotspot VIIRS per provinsi per hari
(Low ≤ 5, Medium 6–10, High > 10 titik); ambang ini adalah konvensi penelitian, bukan standar resmi.

## Menjalankan
1. Berkas model (`model/meta.json`, `xgb_h1.json`, `xgb_h3.json`, `xgb_h7.json`) sudah disertakan. Jika model dilatih ulang, timpa keempat berkas itu dengan keluaran sel "Model final" notebook pelatihan.
2. `python cek_model.py` — memastikan model dan meta cocok (31 fitur, 3 kelas, jumlah pohon = 3 × n_iter).
3. `python -m venv .venv` → aktifkan → `pip install -r requirements.txt` → `python app.py`
4. Buka http://127.0.0.1:5000

## Input dan fitur
Halaman menerima **11 input mentah**: provinsi, tanggal data terakhir, horizon, deret hotspot harian 60 hari, deret curah hujan harian 60–90 hari,
dan enam nilai harian (suhu, kelembapan, penyinaran, angin, ENSO bulan lalu, IOD bulan lalu).
`serving.py` menurunkan **31 fitur model** dari input itu (21 fitur numerik + 10 fitur provinsi one-hot) dengan rumus yang sama seperti `build_features()` di notebook pelatihan.
Tombol "Detail fitur" pada hasil menampilkan semua fitur yang dihitung.

## Keterbatasan (harap dibaca sebelum dipakai)
- Model dilatih dan divalidasi pada data 2012–2020. Tanggal di luar rentang itu memunculkan peringatan dan hasilnya tidak tervalidasi.
- Skor adalah peringkat risiko, bukan peluang terkalibrasi (memakai bobot dan skala kelas).
- Sistem belum dievaluasi dengan data aktual setelah 2020 dan belum melalui uji kegunaan. Pemeriksaan konsistensi perangkat lunak
  hanya memastikan fitur dan keluaran sistem sama dengan pelatihan; ini bukan bukti validitas prediksi.
- Gunakan sebagai alat bantu prioritas pemantauan bersama sistem peringkat bahaya kebakaran (FDRS) dan penilaian petugas lapangan.

## Reproduksibilitas
Seed 42; pelatihan dijalankan di CPU. Berkas model JSON disimpan dengan XGBoost 3.4.1 (tercatat di berkas model); gunakan versi yang sama (`requirements.txt`) agar terbaca dengan benar. Detail lengkap replikasi ada di README repositori (bagian 4).
`contoh_input/` berisi contoh data (Riau, 14 September 2019, di dalam periode data) untuk mencoba tampilan.
