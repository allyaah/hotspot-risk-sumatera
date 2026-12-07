"""Pembentukan fitur saat INFERENSI. Rumusnya identik dengan build_features() di notebook pelatihan
(log1p, rata-rata bergulir 3/7/14/30/60 hari, puncak 7 hari, hari sejak hotspot terakhir (maks 60),
hujan kumulatif 7/30/60 hari, hari kering berturut-turut (maks 90), sin/cos musim, one-hot provinsi)."""
import math
from datetime import date
import numpy as np

N_HS, N_RR_MIN, N_RR_MAX = 60, 60, 90
LIMITS = {'TAVG': (15, 36, '°C'), 'RH_AVG': (20, 100, '%'), 'SS': (0, 14, 'jam'), 'FF_AVG': (0, 30, 'm/s'),
          'ENSO': (-4, 4, '°C'), 'IOD': (-3, 3, '°C')}

def _series(raw, name, nmin, nmax):
    if isinstance(raw, str):
        raw = [x for x in raw.replace(';', ' ').replace(',', ' ').split()]
    try: v = [float(x) for x in raw]
    except ValueError: raise ValueError(f'{name}: ada nilai yang bukan angka')
    if len(v) < nmin: raise ValueError(f'{name}: dibutuhkan minimal {nmin} hari, yang diisi baru {len(v)} hari')
    if any(x < 0 for x in v): raise ValueError(f'{name}: tidak boleh ada nilai negatif')
    return v[-nmax:]

def compute_features(provinces, d):
    prov = d['province']
    if prov not in provinces: raise ValueError('Provinsi tidak dikenal')
    hs = _series(d['hotspot_series'], 'Data hotspot', N_HS, N_HS)
    rr = _series(d['rain_series'], 'Data curah hujan', N_RR_MIN, N_RR_MAX)
    x = [math.log1p(v) for v in hs]
    f = {'hs_log0': x[-1]}
    for w in (3, 7, 14, 30, 60): f[f'hs_m{w}'] = float(np.mean(x[-w:]))
    f['hs_max7'] = float(max(x[-7:]))
    k = 0
    for v in reversed(hs):
        if v > 0: break
        k += 1
    f['hs_since'] = float(min(k, 60))
    f['RR'] = rr[-1]
    for w in (7, 30, 60): f[f'rr_sum{w}'] = float(sum(rr[-w:]))
    k = 0
    for v in reversed(rr):
        if v >= 1: break
        k += 1
    f['dry_run'] = float(min(k, 90))
    warn = []
    for key in ('TAVG', 'RH_AVG', 'SS', 'FF_AVG', 'ENSO', 'IOD'):
        if str(d.get(key, '')).strip() == '': raise ValueError(f'Kolom {key} belum diisi')
        f[key] = float(d[key]); lo, hi, u = LIMITS[key]
        if not lo <= f[key] <= hi: warn.append(f'{key} = {f[key]} di luar rentang wajar ({lo} s.d. {hi} {u})')
    doy = date.fromisoformat(d['date']).timetuple().tm_yday
    f['sin_doy'] = math.sin(2 * math.pi * doy / 365.25); f['cos_doy'] = math.cos(2 * math.pi * doy / 365.25)
    for p in provinces: f['prov_' + p] = 1.0 if p == prov else 0.0
    return f, warn
