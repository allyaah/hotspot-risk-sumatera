"""Siapkan 3 berkas masukan notebook dari data mentah unduhan (jalankan SEBELUM notebook).

Struktur masukan (data mentah, lihat data/README.md):
  data/raw/kaggle/station_detail.csv, climate_data.csv     (Kaggle "Climate Data Daily IDN", asal BMKG)
  data/raw/firms/fire_archive_SV-C2_750329.csv             (NASA FIRMS VIIRS S-NPP 375 m; ganti nama sesuai berkas unduhanmu)
  data/raw/noaa/nino34.long.anom.csv, dmi.had.long.csv     (NOAA PSL)
Keluaran (dibaca notebook):
  data/DATASET CUACA/BMKG_Sumatera_10Provinsi_2010_2020.csv
  data/DATASET HOTSPOT/HOTSPOT_Sumatera_10Provinsi_20102_2026.csv
  data/DATASET ENSO/ENSOIOD_INSONESIA_2010_2025.csv

Pemakaian:  python scripts/prepare_inputs.py [weather|hotspot|enso|all]
Catatan: penyaringan hotspot di sini hanya kasar (kotak batas per provinsi); penetapan provinsi final memakai
poligon GADM 4.1 di notebook (sel 7), yang juga menyaring type == 0.
"""
import os, sys
import pandas as pd

D = "data/"
PROV_MAP = {1: "Aceh", 2: "Sumatera Utara", 3: "Sumatera Barat", 4: "Riau", 5: "Jambi",
            6: "Sumatera Selatan", 7: "Bengkulu", 8: "Lampung", 9: "Bangka Belitung", 10: "Kepulauan Riau"}

SUMATERA_BBOX = {
    "Aceh":             {"lat_min": 2.0,  "lat_max": 6.5,  "lon_min": 94.5,  "lon_max": 99.0},
    "Sumatera Utara":   {"lat_min": 1.0,  "lat_max": 4.5,  "lon_min": 97.0,  "lon_max": 100.5},
    "Sumatera Barat":   {"lat_min": -3.5, "lat_max": 1.5,  "lon_min": 98.0,  "lon_max": 102.0},
    "Riau":             {"lat_min": -1.5, "lat_max": 2.5,  "lon_min": 100.0, "lon_max": 104.5},
    "Jambi":            {"lat_min": -3.0, "lat_max": 0.5,  "lon_min": 101.0, "lon_max": 105.0},
    "Sumatera Selatan": {"lat_min": -5.0, "lat_max": -1.0, "lon_min": 102.0, "lon_max": 106.5},
    "Bengkulu":         {"lat_min": -5.0, "lat_max": -2.0, "lon_min": 100.0, "lon_max": 104.0},
    "Lampung":          {"lat_min": -6.0, "lat_max": -3.5, "lon_min": 103.5, "lon_max": 106.5},
    "Bangka Belitung":  {"lat_min": -3.5, "lat_max": -1.5, "lon_min": 105.0, "lon_max": 109.0},
    "Kepulauan Riau":   {"lat_min": -1.0, "lat_max": 4.5,  "lon_min": 103.0, "lon_max": 109.5},
}


def prepare_weather():
    st = pd.read_csv(D + "raw/kaggle/station_detail.csv")
    cl = pd.read_csv(D + "raw/kaggle/climate_data.csv")
    st = st[st["province_id"].isin(PROV_MAP)]                      # province_id 1-10 = 10 provinsi Sumatera
    print(f"Jumlah stasiun di 10 provinsi Sumatera: {st['station_id'].nunique()}")
    df = cl[cl["station_id"].isin(st["station_id"])].merge(
        st[["station_id", "province_id", "station_name", "region_name", "latitude", "longitude"]],
        on="station_id", how="left")
    df["PROVINSI"] = df["province_id"].map(PROV_MAP)
    df = df.rename(columns={"date": "TANGGAL", "Tx": "TX", "Tn": "TN", "Tavg": "TAVG", "RH_avg": "RH_AVG",
                            "ss": "SS", "ff_x": "FF_X", "ff_avg": "FF_AVG"})
    df["TANGGAL"] = pd.to_datetime(df["TANGGAL"], dayfirst=True)   # format DD-MM-YYYY
    df["TAHUN"], df["BULAN"], df["HARI"] = df["TANGGAL"].dt.year, df["TANGGAL"].dt.month, df["TANGGAL"].dt.day
    cols = ["TANGGAL", "TX", "TN", "TAVG", "RH_AVG", "RR", "SS", "FF_X", "FF_AVG",
            "PROVINSI", "TAHUN", "BULAN", "HARI", "station_id", "station_name"]
    for k in cols:
        if k not in df.columns: df[k] = None
    df = df[cols].sort_values(["TANGGAL", "PROVINSI"]).reset_index(drop=True)
    out = D + "DATASET CUACA/BMKG_Sumatera_10Provinsi_2010_2020.csv"
    os.makedirs(os.path.dirname(out), exist_ok=True); df.to_csv(out, index=False)
    print(f"[DONE] {out} | baris {len(df)} | tahun {df['TAHUN'].min()}-{df['TAHUN'].max()}")


def prepare_hotspot(src=D + "raw/firms/fire_archive_SV-C2_750329.csv"):
    df = pd.read_csv(src)
    print(f"[HOTSPOT] shape awal {df.shape}")

    def assign(lat, lon):
        for prov, b in SUMATERA_BBOX.items():
            if b["lat_min"] <= lat <= b["lat_max"] and b["lon_min"] <= lon <= b["lon_max"]:
                return prov
        return None
    df["PROVINSI"] = [assign(a, o) for a, o in zip(df["latitude"], df["longitude"])]
    df = df[df["PROVINSI"].notna()].copy()
    df["TANGGAL"] = pd.to_datetime(df["acq_date"])
    df["TAHUN"], df["BULAN"], df["HARI"] = df["TANGGAL"].dt.year, df["TANGGAL"].dt.month, df["TANGGAL"].dt.day
    out = D + "DATASET HOTSPOT/HOTSPOT_Sumatera_10Provinsi_20102_2026.csv"
    os.makedirs(os.path.dirname(out), exist_ok=True); df.to_csv(out, index=False)
    print(f"[DONE] {out} | titik {len(df)} | tahun {df['TAHUN'].min()}-{df['TAHUN'].max()}")


def _index(path, name, missing, lo, hi, pos, neg, pos_label, neg_label, phase):
    d = pd.read_csv(path)
    d.columns = ["Date", name]                                     # nama kolom asli sangat panjang
    d["Date"] = pd.to_datetime(d["Date"])
    d["TAHUN"], d["BULAN"] = d["Date"].dt.year, d["Date"].dt.month
    d.loc[d[name] == missing, name] = None
    d = d[(d["TAHUN"] >= lo) & (d["TAHUN"] <= hi)].copy()
    d[phase] = d[name].apply(lambda v: "Unknown" if pd.isna(v) else pos_label if v >= pos else neg_label if v <= neg else "Netral")
    return d


def prepare_enso_iod():
    e = _index(D + "raw/noaa/nino34.long.anom.csv", "ENSO_INDEX", -99.99, 2010, 2025, 0.5, -0.5, "El Nino", "La Nina", "FASE_ENSO")
    i = _index(D + "raw/noaa/dmi.had.long.csv", "IOD_INDEX", -9999, 2010, 2025, 0.4, -0.4, "IOD Positif", "IOD Negatif", "FASE_IOD")
    out_df = e[["TAHUN", "BULAN", "ENSO_INDEX", "FASE_ENSO"]].merge(
        i[["TAHUN", "BULAN", "IOD_INDEX", "FASE_IOD"]], on=["TAHUN", "BULAN"], how="outer")
    out = D + "DATASET ENSO/ENSOIOD_INSONESIA_2010_2025.csv"
    os.makedirs(os.path.dirname(out), exist_ok=True); out_df.to_csv(out, index=False)
    print(f"[DONE] {out} | baris {len(out_df)}")


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what in ("weather", "all"): prepare_weather()
    if what in ("hotspot", "all"): prepare_hotspot()
    if what in ("enso", "all"): prepare_enso_iod()
