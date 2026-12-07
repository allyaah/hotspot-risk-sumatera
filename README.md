# Hotspot Risk Prediction for Sumatra (XGBoost)

Code, trained models, and a single-page web interface for predicting the daily **hotspot-activity risk class**
(Low / Medium / High) per Sumatran province at horizons of 1, 3, and 7 days, using XGBoost.

- Classes are defined from the daily count of VIIRS hotspots per province: Low ≤ 5, Medium 6–10, High > 10.
  These thresholds are a research convention, not an official standard.
- Training and validation period: **2012–2020**. Predictions outside this period are not validated.
- This repository accompanies the manuscript *"[Benchmarking XGBoost for Multi-Horizon Forest Fire Risk Classification in Sumatra Using Hotspot, Weather, and Climate Data]"*, currently under review.
  The article citation will be added after publication.

## 1. Repository layout

```
notebook/Pipeline_Prediksi_Hotspot_Sumatera.ipynb   full pipeline: data -> experiments -> final model -> system consistency test
PP_BENAR_REVISI/     Flask web system + trained models (model/xgb_h{1,3,7}.json, model/meta.json)
scripts/             prepare_inputs.py (raw downloads -> notebook inputs), print_environment.py, sanitize_notebook.py
data/                empty; raw data is NOT distributed (see data/README.md)
requirements.txt             pinned environment for the web system
requirements-notebook.txt    pinned environment of the training notebook
```

## 2. Data sources (raw data are not included)

| Data | Source | Used for | Access date |
|---|---|---|---|
| Hotspots (VIIRS S-NPP 375 m, SV-C2; 1,262,761 detections in the file, 2012-01-20 to 2026-03-31; only type 0 and dates up to 2020-12-31 are used; MODIS not used) | NASA FIRMS, <https://firms.modaps.eosdis.nasa.gov/download/> | hotspot history and target labels | 1 February 2026 |
| Daily weather (TAVG, RH_AVG, RR, SS, FF_AVG; TX, TN, FF_X for quality control only), 46 BMKG stations, 2010-2020 | Kaggle "Climate Data Daily IDN" (`greegtitan/indonesia-climate`), originally from BMKG: <https://www.kaggle.com/datasets/greegtitan/indonesia-climate> | weather features | 1 February 2026 |
| ENSO (Nino 3.4 anomaly; missing = -99.99) and IOD (Dipole Mode Index, HadISST1.1; missing = -9999), monthly, lagged by one month | NOAA Physical Sciences Laboratory, <https://psl.noaa.gov/data/timeseries/month/> (files `nino34.long.anom.csv`, `dmi.had.long.csv`) | ENSO and IOD features | 1 February 2026 |
| Province boundaries (`gadm41_IDN_1.json`) | GADM 4.1, <https://gadm.org> | point-in-polygon assignment of hotspots to provinces | 1 February 2026 |

**How to download:** see [`data/README.md`](data/README.md) for the expected folder structure and file names.

### Licensing and terms of use

- **NASA FIRMS:** NASA supports full and open sharing of FIRMS data and asks users to cite/acknowledge it
  (LANCE/FIRMS citation and acknowledgement guidance on Earthdata). Cite the product you downloaded.
- **Kaggle dataset:** the dataset page lists its license as *"Data files (c) Original Authors"*, i.e. no open license
  that permits redistribution is granted. The underlying records come from BMKG.
- **BMKG:** the BMKG website terms of use ask that BMKG data be attributed as "Sumber: BMKG" and require written
  permission from BMKG for repackaging, integration into third-party applications, and commercial use.
  Automated scraping of the BMKG web interface is not permitted.
- **GADM:** free for academic and other non-commercial use; redistribution or commercial use requires prior
  permission (<https://gadm.org/license.html>). Using GADM-based maps in academic articles is allowed.
- **NOAA PSL indices:** cite as suggested on the PSL page ("Accessed [day month year] from ...").

Because of these terms, the repository does not redistribute raw data. The only data-derived content shipped is
aggregate statistics in `model/meta.json` (feature ranges, per-province medians) and one example input in
`PP_BENAR_REVISI/contoh_input/` for testing the interface (source: BMKG via the Kaggle compilation; NASA FIRMS).

## 3. How to reproduce

1. Create the environment: `python -m venv .venv`, activate it, `pip install -r requirements.txt`
   (web system) and/or `pip install -r requirements-notebook.txt` (notebook).
2. Download the raw data as described in `data/README.md` (into `data/raw/`), then run `python scripts/prepare_inputs.py all`
   to create the three input files the notebook reads (BMKG weather, hotspots, ENSO/IOD).
3. Open `notebook/Pipeline_Prediksi_Hotspot_Sumatera.ipynb` and run it from top to bottom **from the repository root**
   (paths are relative: `data/`, `outputs/`, `PP_BENAR_REVISI/`). Set `QUICK_TEST = True` for a ~10-15 minute check;
   the full run (`False`) takes about 2 hours on CPU, and per-fold results are cached so it can be resumed.
   Section 13 exports `meta.json` and `xgb_h{1,3,7}.json` to `outputs/final/`; copy them to `PP_BENAR_REVISI/model/`.
4. Check the model files: `python PP_BENAR_REVISI/cek_model.py`.
5. Start the interface: `cd PP_BENAR_REVISI && python app.py`, then open <http://127.0.0.1:5000>.

## 4. Replication details

### 4.1 Software, hardware, and randomness

Values below are those printed by the notebook's replication cell (Google Colab).

| Item | Value |
|---|---|
| Python | 3.13.18 (notebook); 3.12 (web system) |
| NumPy / pandas / SciPy | 2.4.6 / 2.2.3 / 1.16.3 |
| scikit-learn | 1.6.1 |
| XGBoost | 3.4.1 |
| TensorFlow (Keras) | 2.22.0 |
| Shapely | 2.2.0 |
| statsmodels, imbalanced-learn, matplotlib | 0.15.0 / 0.14.2 / 3.10.0 |
| Hardware | CPU only (no GPU: `nvidia-smi` not available); Intel(R) Xeon(R) CPU @ 2.20GHz |
| Random seed | `SEED = 42` for XGBoost, random-search sampling, bootstrap, and `tf.keras.utils.set_random_seed(42)`; TensorFlow intra/inter-op threads = 1, XGBoost `n_jobs = 1` |
| Run settings | `N_CAND = 8`, `N_CAND_FINAL = 12`, `N_BOOT = 300`, test years 2016-2020, horizons 1/3/7 |
| Runtime | about 2 hours for the full run |

### 4.2 Data processing

- Panel: 10 provinces x daily, 2012-01-20 to 2020-12-31 (32,690 province-days; 1,053,965 hotspots). Days without detections are set to 0.
- Hotspots: only type 0 (presumed vegetation fire), up to 2020-12-31. Each point is assigned to a province by point-in-polygon with GADM 4.1 level-1 boundaries (1,053,589 points); points outside the polygons within 0.05 degrees (about 5 km) go to the nearest province (376 points); the rest (44,806, e.g. Malaysian territory or sea) are discarded. Result: 1,053,965 hotspots.
- Weather: values outside physical ranges are set to missing (TX 15-42, TN 10-32, TAVG 15-36, RH_AVG 20-100, RR 0-400, SS 0-14,
  FF_X 0-60, FF_AVG 0-30), then averaged across stations per province-day.
- ENSO and IOD monthly values are lagged by one month (causal).
- Features: 31 (hotspot history, weather, ENSO, IOD, seasonality, province one-hot); labels: Low <= 5, Medium 6-10, High > 10 hotspots on day t+H.
- Evaluation: rolling-origin; test year Y in 2016-2020, validation = 365 days before Y, training = earlier targets;
  warm-up starts 2012-03-20. Final models: trained on 2012-2019, validated on 2020 (early stopping, class scale), refit on all 2012-2020.

### 4.3 XGBoost settings of the final models (from `model/meta.json`)

Objective: 3-class softmax; class-score scaling applied to predicted probabilities at inference.

| Horizon | n_iter (trees per class) | max_depth | learning_rate | subsample | colsample_bytree | min_child_weight | gamma | reg_lambda | reg_alpha | class scale (L/M/H) | n_train | validation Macro-F1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H+1 | 64 | 4 | 0.10 | 1.0 | 0.3 | 20 | 0.3 | 20.0 | 0.1 | 1.0 / 1.5 / 1.5 | 32,070 | 0.566 |
| H+3 | 66 | 4 | 0.10 | 1.0 | 0.3 | 20 | 0.3 | 20.0 | 0.1 | 1.0 / 2.0 / 2.0 | 32,030 | 0.489 |
| H+7 | 151 | 5 | 0.05 | 0.8 | 0.7 | 50 | 3.0 | 1.0 | 1.0 | 1.0 / 1.5 / 1.5 | 31,950 | 0.467 |

The hyperparameter ranges were frozen using pre-test data only (train through 2013, validate 2014; 30 wide random candidates, top 8 define the ranges).

### 4.4 LSTM comparison model

| Item | Value |
|---|---|
| Framework | TensorFlow 2.22.0 / Keras |
| Input | sequence of 14 days; per day 20 features: log1p hotspot count, TAVG, RH_AVG, log1p(RR), SS, FF_AVG, ENSO, IOD (standardized with training mean/SD), sin/cos day-of-year, 10 province one-hot (not standardized) |
| Architecture | LSTM(units) -> Dropout -> Dense(32, ReLU) -> Dense(3, softmax) |
| Loss, optimizer | sparse categorical cross-entropy, Adam |
| Class weighting | sqrt(n / (3 n_class)) per class |
| Random search (`N_CAND = 8`, seed 42) | units {32, 64, 128}; dropout {0.2, 0.3, 0.5}; learning rate {3e-4, 1e-3, 3e-3}; batch size {128, 256, 512}; max epochs {25, 40} |
| Early stopping | monitor `val_loss`, patience 4, restore best weights |
| Selection | candidate with highest validation Macro-F1 after tuning class-score scale on the validation year; selected configuration is returned in the `cfg` field of `run_lstm_tuned` |
| Split | same rolling-origin folds as the other models (4.2) |
| SBi-LSTM-XGBoost | two stacked bidirectional LSTM layers (32 and 16 units), dropout 0.3, Dense(16) embedding concatenated with the tabular features and fed to XGBoost |

### 4.5 BMKG stations and imputation

Number of distinct `station_id` per province in the weather file (2010-2020):

| Province | Stations |
|---|---|
| Aceh | 6 |
| North Sumatra | 10 |
| West Sumatra | 5 |
| Riau | 3 |
| Riau Islands | 6 |
| Jambi | 3 |
| South Sumatra | 2 |
| Bengkulu | 3 |
| Bangka Belitung | 4 |
| Lampung | 4 |
| **Total** | **46** |

Imputation (causal), applied to the province-day panel after averaging across stations: (1) forward fill within province for up to 14 days;
(2) remaining gaps filled with the median of the same province and calendar month from the reference period before 2016.
Share of province-day values filled (%), 32,690 province-days:

| Variable | Filled by forward fill | Filled by province-month median |
|---|---|---|
| TAVG | 0.60 | 0.00 |
| RH_AVG | 0.60 | 0.00 |
| RR | 5.80 | 0.01 |
| SS | 0.63 | 0.00 |
| FF_AVG | 0.50 | 0.00 |
| TX (QC only) | 0.81 | 0.00 |
| TN (QC only) | 0.60 | 0.00 |
| FF_X (QC only) | 0.50 | 0.00 |

The same numbers are written by the notebook to `outputs/proporsi_imputasi_cuaca.csv` and `outputs/stasiun_bmkg_per_provinsi.csv`.

## 5. Limitations

- Trained and validated on 2012–2020 only; the interface warns for dates outside this range.
- Scores are risk rankings, not calibrated probabilities.
- The system has not been evaluated on post-2020 observations or in a usability study.
- Use only as a decision-support aid alongside official fire danger rating systems and field assessment.

## 6. Citation

If you use this code or the models, please cite the Zenodo release:

> Hayatri, A. (2026). *Hotspot risk prediction system for Sumatra (XGBoost): code, trained models, and web interface* (v1.0.0) [Software]. 

See also `allyaah.

## 7. License


Third-party data keep their original licenses and terms (section 2).
