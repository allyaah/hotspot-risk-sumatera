"""Sistem prediksi risiko hotspot Sumatera (XGBoost). Jalankan:  python app.py  ->  http://127.0.0.1:5000"""
import json, os
from datetime import date, timedelta
import numpy as np, xgboost as xgb
from flask import Flask, render_template, request, jsonify
from serving import compute_features

BASE = os.path.dirname(os.path.abspath(__file__))
META = json.load(open(os.path.join(BASE, 'model', 'meta.json'), encoding='utf-8'))
FEATURES, GROUPS, PROVS = META['features'], META['groups'], META['provinces']
MODELS = {}
for h in ('1', '3', '7'):
    b = xgb.Booster(); b.load_model(os.path.join(BASE, 'model', f'xgb_h{h}.json')); MODELS[h] = b
CLASSES = ['Low', 'Medium', 'High']; LABEL_ID = {'Low': 'Rendah', 'Medium': 'Sedang', 'High': 'Tinggi'}
GROUP_ID = {'Hotspot': 'Riwayat hotspot', 'Weather': 'Cuaca', 'ENSO': 'ENSO', 'IOD': 'IOD', 'Season': 'Musim', 'Province': 'Provinsi'}
FEAT_ID = {'hs_log0': 'Hotspot hari ini', 'hs_m3': 'Rata-rata hotspot 3 hari', 'hs_m7': 'Rata-rata hotspot 7 hari', 'hs_m14': 'Rata-rata hotspot 14 hari',
           'hs_m30': 'Rata-rata hotspot 30 hari', 'hs_m60': 'Rata-rata hotspot 60 hari', 'hs_max7': 'Hotspot tertinggi 7 hari',
           'hs_since': 'Hari sejak hotspot terakhir', 'TAVG': 'Suhu rata-rata', 'RH_AVG': 'Kelembapan udara', 'RR': 'Hujan hari ini',
           'SS': 'Lama penyinaran matahari', 'FF_AVG': 'Kecepatan angin', 'rr_sum7': 'Hujan 7 hari', 'rr_sum30': 'Hujan 30 hari',
           'rr_sum60': 'Hujan 60 hari', 'dry_run': 'Hari kering berturut-turut', 'ENSO': 'Indeks ENSO', 'IOD': 'Indeks IOD',
           'sin_doy': 'Pola musim', 'cos_doy': 'Pola musim'}
for p in PROVS: FEAT_ID['prov_' + p] = 'Provinsi ' + p
F2G = {f: g for g, fs in GROUPS.items() for f in fs}
app = Flask(__name__)

def model_info():
    return {h: dict(file=f'xgb_h{h}.json', trees=META['horizons'][h]['n_iter'], val_f1=round(META['horizons'][h]['val_macro_f1'], 3),
                    n_train=META['horizons'][h]['n_train']) for h in ('1', '3', '7')}

@app.route('/')
def index():
    return render_template('index.html', provs=PROVS, today=date.today().isoformat(), info=model_info(), n_features=len(FEATURES))

@app.route('/api/predict', methods=['POST'])
def predict():
    d = request.get_json(force=True)
    try:
        f, warn = compute_features(PROVS, d); h = str(d.get('horizon', '1'))
        x = np.array([[f[c] for c in FEATURES]], dtype=float); m = MODELS[h]; info = META['horizons'][h]
        dm = xgb.DMatrix(x); proba = m.predict(dm)[0]
        s = np.array(info['scale']); adj = proba * s; adj = adj / adj.sum(); k = int(np.argmax(proba * s))
        contrib = m.predict(dm, pred_contribs=True)[0][k][:-1]
        groups = {g: float(sum(contrib[FEATURES.index(c)] for c in cs)) for g, cs in GROUPS.items()}
        tot = sum(abs(a) for a in groups.values()) or 1.0
        glist = sorted([dict(name=GROUP_ID[g], shap=a, share=abs(a) / tot * 100) for g, a in groups.items()], key=lambda r: -abs(r['shap']))
        top, seen = [], set()
        for i in sorted(range(len(FEATURES)), key=lambda i: -abs(contrib[i])):
            c = FEATURES[i]
            if c.startswith('prov_') and f[c] == 0: continue
            nm = FEAT_ID[c]
            if nm in seen: continue
            seen.add(nm); top.append(dict(name=nm, shap=float(contrib[i]), group=GROUP_ID[F2G[c]]))
            if len(top) == 5: break
        dt = date.fromisoformat(d['date'])
        if not 2012 <= dt.year <= 2020:      # [REVISI R1] model dilatih dan divalidasi hanya pada 2012-2020
            warn.append(f'Tanggal data {dt.isoformat()} berada di luar periode pelatihan model (2012–2020); hasil ini bukan hasil yang divalidasi.')
        tgt = (dt + timedelta(days=int(h))).strftime('%d %b %Y')
        return jsonify(ok=True, cls=k, label=CLASSES[k], label_id=LABEL_ID[CLASSES[k]], target=tgt, horizon=h, warn=warn,
                       score={LABEL_ID[c]: float(p) for c, p in zip(CLASSES, adj)}, groups=glist, features=top,
                       used={**{FEAT_ID.get(c, c) + (' (' + c + ')'): round(f[c], 4) for c in FEATURES if not c.startswith('prov_')},
                             'Provinsi (10 fitur one-hot)': d['province'] + ' = 1, provinsi lain = 0'},
                       n_features=len(FEATURES), n_inputs=11,      # [REVISI R1] 11 input mentah -> 31 fitur model
                       trees=info['n_iter'], model=f'xgb_h{h}.json', scale=info['scale'], val_f1=round(info['val_macro_f1'],3), narrative=narrative(CLASSES[k], d['province'], tgt, glist, top))
    except Exception as e:
        return jsonify(ok=False, error=str(e)), 400

def narrative(cls, prov, tgt, groups, top):
    arti = {'Low': 'rendah (≤5 titik/hari)', 'Medium': 'sedang (6–10 titik/hari)', 'High': 'tinggi (>10 titik/hari)'}[cls]
    up = [t['name'].lower() for t in top if t['shap'] > 0][:3]; dn = [t['name'].lower() for t in top if t['shap'] < 0][:2]
    t = f"Model memperkirakan aktivitas hotspot di <b>{prov}</b> pada <b>{tgt}</b> berada pada kelas <b>{arti}</b>. Kelompok data paling menentukan: <b>{groups[0]['name'].lower()}</b> ({groups[0]['share']:.0f}%). "
    if up: t += 'Mendorong ke kelas ini: ' + ', '.join(up) + '. '
    if dn: t += 'Menahan: ' + ', '.join(dn) + '. '
    return t + 'Skor adalah peringkat risiko, bukan peluang pasti; penjelasan menunjukkan cara model bekerja, bukan penyebab kebakaran.'

if __name__ == '__main__':
    app.run(debug=False, host='127.0.0.1', port=5000)
