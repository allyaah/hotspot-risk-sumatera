"""Cetak informasi lingkungan untuk tabel replikasi (README bagian 4).
Jalankan di lingkungan yang SAMA dengan pelatihan (mis. sel Colab: !python print_environment.py).
Untuk Colab, ganti baris ini dengan `!pip freeze | grep -iE "xgboost|scikit|pandas|numpy|tensorflow|torch|imbalanced|shap"`."""
import importlib.metadata as md, platform, os, subprocess, sys

print("Python      :", sys.version.split()[0])
print("OS          :", platform.platform())
print("CPU         :", platform.processor() or platform.machine(), "| core logis:", os.cpu_count())
try:
    mem = [l for l in open("/proc/meminfo") if l.startswith("MemTotal")][0].split()[1]
    print("RAM         :", round(int(mem) / 1024 / 1024, 1), "GB")
except Exception:
    print("RAM         : (tidak terbaca)")
try:
    out = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"],
                         capture_output=True, text=True, timeout=10).stdout.strip()
    print("GPU         :", out or "tidak ada")
except Exception:
    print("GPU         : tidak ada / nvidia-smi tidak tersedia")
for name in ("numpy", "pandas", "scipy", "sklearn", "xgboost", "tensorflow", "keras", "torch",
             "imblearn", "shap", "matplotlib", "flask"):
    dist = {"sklearn": "scikit-learn", "imblearn": "imbalanced-learn"}.get(name, name)
    try:
        print(f"{name:<12}:", md.version(dist))
    except Exception:
        pass
