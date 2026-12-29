import subprocess
import os
from PIL import Image

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "diagram_output_bw")
os.makedirs(OUTPUT_DIR, exist_ok=True)

EDGE_PATH = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

targets = [
    ("http://localhost:5173/", "fig_4_ui_shop.png", "Giao diện Cửa hàng GlobalMart và danh mục sản phẩm"),
    ("http://localhost:5173/orders", "fig_4_ui_orders.png", "Giao diện Quản lý đơn hàng và dòng thời gian ký quỹ"),
    ("http://localhost:5173/seller", "fig_4_ui_seller.png", "Giao diện Kênh người bán và thanh khoản nội tệ"),
    ("http://localhost:5173/oracle", "fig_4_ui_oracle.png", "Giao diện Giám sát tỷ giá Chainlink Oracle và thử nghiệm depeg"),
]

for url, filename, label in targets:
    out_path = os.path.join(OUTPUT_DIR, filename)
    cmd = [
        EDGE_PATH,
        "--headless",
        "--disable-gpu",
        "--window-size=1280,820",
        "--virtual-time-budget=6000",
        f"--screenshot={out_path}",
        url
    ]
    print(f"Đang chụp: {label} ({url})...")
    subprocess.run(cmd, check=True)
    if os.path.exists(out_path):
        size_kb = os.path.getsize(out_path) / 1024
        print(f"-> Đã lưu: {filename} ({size_kb:.1f} KB)")

print("Hoàn tất chụp 4 màn hình thực tế!")
