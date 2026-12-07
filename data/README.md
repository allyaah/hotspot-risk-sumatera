# Data

Data mentah **tidak** disertakan di repositori ini (ketentuan lisensi/penggunaan sumber; lihat README utama, bagian 2).
Semua sumber diakses pada 1 Februari 2026. Unduh dari sumber resmi, letakkan di `data/raw/`, lalu jalankan
`python scripts/prepare_inputs.py all` untuk membuat tiga berkas masukan notebook. Isi folder ini diabaikan Git.

```
data/
├── raw/
│   ├── kaggle/station_detail.csv, climate_data.csv
│   ├── firms/fire_archive_SV-C2_750329.csv        (nama berkas = nama unduhan FIRMS-mu)
│   └── noaa/nino34.long.anom.csv, dmi.had.long.csv
├── BATAS_PROVINSI/gadm41_IDN_1.json                (unduh manual dari GADM)
├── DATASET CUACA/BMKG_Sumatera_10Provinsi_2010_2020.csv       (dibuat prepare_inputs.py)
├── DATASET HOTSPOT/HOTSPOT_Sumatera_10Provinsi_20102_2026.csv (dibuat prepare_inputs.py)
└── DATASET ENSO/ENSOIOD_INSONESIA_2010_2025.csv               (dibuat prepare_inputs.py)
```

| Berkas mentah | Sumber | Cara unduh |
|---|---|---|
| `station_detail.csv`, `climate_data.csv` | Kaggle "Climate Data Daily IDN" (asal BMKG) | https://www.kaggle.com/datasets/greegtitan/indonesia-climate → Download |
| `fire_archive_SV-C2_*.csv` | NASA FIRMS, VIIRS S-NPP 375 m (SV-C2), arsip standar | https://firms.modaps.eosdis.nasa.gov/download/ → Create new request → area Sumatera, 2012-01-20 s.d. 2026-03-31, CSV |
| `nino34.long.anom.csv`, `dmi.had.long.csv` | NOAA PSL: Niño 3.4 anomaly; Dipole Mode Index (HadISST1.1) | https://psl.noaa.gov/data/timeseries/month/ (kode hilang: -99.99 dan -9999) |
| `gadm41_IDN_1.json` | GADM 4.1, Indonesia, level 1 | https://gadm.org/download_country.html |

Catatan: `prepare_inputs.py` memakai `province_id` 1–10 pada `station_detail.csv` sebagai 10 provinsi Sumatera dan hanya menyaring
hotspot dengan kotak batas kasar; penetapan provinsi final dan penyaringan `type == 0` dilakukan notebook (sel 7) dengan poligon GADM.
