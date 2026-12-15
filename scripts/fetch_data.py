#!/usr/bin/env python3
"""Get the Olist public dataset into data/raw/olist/.

Order of attempts: files already present -> zip in data/raw/ -> kagglehub -> kaggle CLI.
  python scripts/fetch_data.py          # try to obtain
  python scripts/fetch_data.py --check  # only verify (exit 2 if missing)
Never fabricate public data: if all attempts fail, stop and ask the user (DATA_MISSING).
"""
import argparse
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
DEST = RAW / "olist"
DATASET = "olistbr/brazilian-ecommerce"
EXPECTED = [
    "olist_customers_dataset.csv",
    "olist_geolocation_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_order_payments_dataset.csv",
    "olist_order_reviews_dataset.csv",
    "olist_orders_dataset.csv",
    "olist_products_dataset.csv",
    "olist_sellers_dataset.csv",
    "product_category_name_translation.csv",
]


def missing():
    return [f for f in EXPECTED if not (DEST / f).exists()]


def from_zip():
    for z in list(RAW.glob("*.zip")) + list(DEST.glob("*.zip")):
        try:
            with zipfile.ZipFile(z) as zf:
                for name in zf.namelist():
                    base = Path(name).name
                    if base in EXPECTED:
                        with zf.open(name) as src, open(DEST / base, "wb") as dst:
                            shutil.copyfileobj(src, dst)
            print(f"extracted from {z.name}")
        except zipfile.BadZipFile:
            print(f"skip bad zip {z.name}")


def from_kagglehub():
    try:
        import kagglehub  # type: ignore
        path = Path(kagglehub.dataset_download(DATASET))
        for f in path.rglob("*.csv"):
            if f.name in EXPECTED:
                shutil.copy2(f, DEST / f.name)
        print(f"kagglehub ok: {path}")
    except Exception as e:  # noqa: BLE001
        print(f"kagglehub failed: {e}")


def from_kaggle_cli():
    if not shutil.which("kaggle"):
        print("kaggle CLI not found")
        return
    r = subprocess.run(["kaggle", "datasets", "download", "-d", DATASET, "-p", str(DEST), "--unzip"],
                       capture_output=True, text=True)
    print(r.stdout[-500:], r.stderr[-500:])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    DEST.mkdir(parents=True, exist_ok=True)
    if not a.check:
        for step in (from_zip, from_kagglehub, from_kaggle_cli):
            if not missing():
                break
            step()
    miss = missing()
    if miss:
        print("DATA_MISSING:", ", ".join(miss))
        print("Fix (user): download https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce "
              "and put the zip (or the 9 CSV files) into data/raw/olist/, "
              "or configure a Kaggle API token (~/.kaggle/kaggle.json).")
        sys.exit(2)
    sizes = {f: (DEST / f).stat().st_size for f in EXPECTED}
    for f, s in sizes.items():
        print(f"  {f}: {s/1e6:.1f} MB")
    print("DATA_OK")


if __name__ == "__main__":
    main()
