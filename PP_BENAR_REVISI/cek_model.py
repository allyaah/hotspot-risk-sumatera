"""Cek bahwa berkas model di folder model/ cocok dengan meta.json (tanpa perlu xgboost).
Jalankan:  python cek_model.py
Gunanya: memastikan model yang dimuat sistem adalah model hasil pelatihan terbaru (jumlah fitur, kelas, dan jumlah pohon sesuai)."""
import json, os, sys
BASE = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(BASE, 'model')
meta = json.load(open(os.path.join(M, 'meta.json'), encoding='utf-8')); ok = True
print(f"Fitur di meta.json: {len(meta['features'])} | kelas: {meta['classes']} | konfigurasi: {meta.get('config')}")
for h in ('1', '3', '7'):
    mj = json.load(open(os.path.join(M, f'xgb_h{h}.json'), encoding='utf-8')); L = mj['learner']
    nf, nc = int(L['learner_model_param']['num_feature']), int(L['learner_model_param']['num_class'])
    trees = len(L['gradient_booster']['model']['trees']); n_iter = meta['horizons'][h]['n_iter']
    good = nf == len(meta['features']) and nc == 3 and trees == 3 * n_iter; ok &= good
    print(f"H+{h}: fitur model={nf}, kelas={nc}, pohon={trees} (n_iter di meta={n_iter} -> {3*n_iter} pohon), "
          f"val Macro-F1={meta['horizons'][h].get('val_macro_f1')}  {'OK' if good else 'TIDAK COCOK'}")
print('HASIL:', 'semua cocok' if ok else 'ADA KETIDAKCOCOKAN: salin ulang seluruh 4 berkas dari model_untuk_sistem.zip'); sys.exit(0 if ok else 1)
