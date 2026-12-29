import subprocess
import time
import urllib.request
import os
import signal
import sys

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "diagram_output_bw")
os.makedirs(OUTPUT_DIR, exist_ok=True)

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
if not os.path.exists(CHROME_PATH):
    CHROME_PATH = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

print(f"Sử dụng trình duyệt: {CHROME_PATH}")

ROOT = os.path.dirname(os.path.dirname(__file__))
dev_script = os.path.join(ROOT, "scripts", "dev.js")

print("Khởi động dev.js...")
proc = subprocess.Popen(["node", dev_script], cwd=ROOT)

def wait_for_url(url, timeout=40):
    start = time.time()
    while time.time() - start < timeout:
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=2) as response:
                if response.status == 200:
                    print(f"Dịch vụ tại {url} đã sẵn sàng!")
                    return True
        except Exception:
            time.sleep(1)
    return False

try:
    ready = wait_for_url("http://localhost:5173/", timeout=35)
    if not ready:
        print("Lỗi: Frontend không khởi động kịp thời.")
        sys.exit(1)

    time.sleep(3) # Đợi nạp dữ liệu ban đầu từ Hardhat node và backend

    pages = [
        ("http://localhost:5173/", "fig_4_ui_shop.png"),
        ("http://localhost:5173/orders", "fig_4_ui_orders.png"),
        ("http://localhost:5173/seller", "fig_4_ui_seller.png"),
        ("http://localhost:5173/oracle", "fig_4_ui_oracle.png"),
    ]

    for url, filename in pages:
        out_file = os.path.join(OUTPUT_DIR, filename)
        cmd = [
            CHROME_PATH,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--window-size=1280,820",
            f"--screenshot={out_file}",
            url
        ]
        print(f"Đang chụp màn hình {url} -> {filename}...")
        subprocess.run(cmd, check=True)
        print(f"Đã chụp thành công: {out_file}")

finally:
    print("Dọn dẹp và dừng dev.js...")
    try:
        # Kill the dev process tree on Windows
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], capture_output=True)
    except Exception as e:
        print("Không thể tắt proc:", e)

print("Hoàn tất chụp màn hình!")
