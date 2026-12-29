import os
import matplotlib.pyplot as plt
import numpy as np

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "diagram_output_bw")
os.makedirs(OUTPUT_DIR, exist_ok=True)

plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['font.family'] = 'sans-serif'

# 1. So sánh thời gian và chi phí: SWIFT vs PayPal vs GlobalMart
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.2), dpi=250)

# Chart 1: Thời gian thanh toán (giờ)
methods = ['SWIFT Quốc tế', 'Cổng PayPal', 'GlobalMart (Hệ thống)']
times = [72.0, 24.0, 0.05] # 72h (3 ngày), 24h (1 ngày), 3 phút (0.05h)
bars1 = ax1.bar(methods, times, color=['#333333', '#777777', '#cccccc'], edgecolor='black', linewidth=1.2, width=0.55)
ax1.set_title('So sánh thời gian xử lý quyết toán', fontsize=11, fontweight='bold', pad=10)
ax1.set_ylabel('Thời gian trung bình (Giờ)', fontsize=10)
ax1.set_ylim(0, 85)
ax1.grid(axis='y', linestyle='--', alpha=0.6)

for bar in bars1:
    yval = bar.get_height()
    if yval < 1:
        label = f"~3 phút\n(Tức thời)"
    else:
        label = f"{int(yval)} giờ\n({int(yval//24)} ngày)"
    ax1.text(bar.get_x() + bar.get_width()/2.0, yval + 2, label, ha='center', va='bottom', fontsize=9, fontweight='bold')

# Chart 2: Tổng chi phí giao dịch (%)
fees = [5.5, 4.8, 1.5] # 5.5%, 4.8%, 1.5%
bars2 = ax2.bar(methods, fees, color=['#333333', '#777777', '#cccccc'], edgecolor='black', linewidth=1.2, width=0.55)
ax2.set_title('So sánh tổng chi phí giao dịch (%)', fontsize=11, fontweight='bold', pad=10)
ax2.set_ylabel('Tỷ lệ phí / giá trị đơn hàng (%)', fontsize=10)
ax2.set_ylim(0, 7.5)
ax2.grid(axis='y', linestyle='--', alpha=0.6)

for bar in bars2:
    yval = bar.get_height()
    label = f"{yval}%\n(Bao gồm FX)"
    ax2.text(bar.get_x() + bar.get_width()/2.0, yval + 0.2, label, ha='center', va='bottom', fontsize=9, fontweight='bold')

plt.tight_layout()
chart_path = os.path.join(OUTPUT_DIR, "fig_5_settlement_comparison_bw.png")
plt.savefig(chart_path)
plt.close()
print("Generated B&W comparison chart at:", chart_path)
