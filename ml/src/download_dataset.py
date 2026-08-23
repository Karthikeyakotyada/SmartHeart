import os
import requests

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
DATA_FILE = os.path.join(DATA_DIR, "cardio_train.csv")

URLS = [
    "https://raw.githubusercontent.com/caravanuden/cardio/master/cardio_train.csv",
    "https://raw.githubusercontent.com/Kafayatjumai/Cardiovascular-Disease-Dataset/main/cardio.csv"
]

def download_dataset():
    os.makedirs(DATA_DIR, exist_ok=True)
    if os.path.exists(DATA_FILE) and os.path.getsize(DATA_FILE) > 1000000:
        print(f"[+] Dataset already exists at {DATA_FILE} ({os.path.getsize(DATA_FILE)} bytes)", flush=True)
        return DATA_FILE

    print("[*] Downloading Kaggle Cardiovascular Disease Dataset (~70,000 records)...", flush=True)
    headers = {'User-Agent': 'Mozilla/5.0'}
    for url in URLS:
        try:
            print(f"[*] Trying source: {url}", flush=True)
            resp = requests.get(url, headers=headers, timeout=30)
            if resp.status_code == 200 and len(resp.content) > 1000000:
                with open(DATA_FILE, "wb") as f:
                    f.write(resp.content)
                print(f"[+] Successfully downloaded dataset ({len(resp.content)} bytes) to {DATA_FILE}", flush=True)
                return DATA_FILE
            else:
                print(f"[-] Status {resp.status_code}, length {len(resp.content)}", flush=True)
        except Exception as e:
            print(f"[-] Failed from {url}: {e}", flush=True)

    raise RuntimeError("Could not download cardio_train.csv from any mirror.")

if __name__ == "__main__":
    download_dataset()
