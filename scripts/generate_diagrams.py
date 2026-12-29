import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# Set clean styling
plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['axes.edgecolor'] = '#94a3b8'
plt.rcParams['axes.linewidth'] = 1.0

OUT_DIR = os.path.join(os.path.dirname(__file__), "diagram_output")
os.makedirs(OUT_DIR, exist_ok=True)

def generate_usecase_diagram():
    fig, ax = plt.subplots(figsize=(11, 7.5), dpi=300)
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 7.5)
    ax.axis('off')

    # Boundary box for System
    rect = patches.FancyBboxPatch((2.2, 0.4), 6.6, 6.7, boxstyle="round,pad=0.2",
                                  ec="#1e3a8a", fc="#f8fafc", lw=2)
    ax.add_patch(rect)
    ax.text(5.5, 6.85, "HỆ THỐNG GLOBALMART (BLOCKCHAIN & DAPP)",
            fontsize=12, fontweight='bold', color='#1e3a8a', ha='center')

    # Actors
    actors = [
        {"name": "Khách hàng\n(Buyer)", "x": 0.9, "y": 4.8, "color": "#0284c7"},
        {"name": "Người bán\n(Seller)", "x": 0.9, "y": 2.0, "color": "#16a34a"},
        {"name": "Quản trị viên\n(Admin)", "x": 10.1, "y": 5.2, "color": "#dc2626"},
        {"name": "Chainlink\nOracle", "x": 10.1, "y": 2.8, "color": "#7c3aed"},
        {"name": "Đối tác\nOff-ramp", "x": 10.1, "y": 1.0, "color": "#ea580c"},
    ]

    for a in actors:
        # Stick figure representation / box
        ax.plot(a['x'], a['y'] + 0.35, 'o', color=a['color'], markersize=14)
        ax.plot([a['x'], a['x']], [a['y'] + 0.22, a['y'] - 0.05], color=a['color'], lw=2.5)
        ax.plot([a['x'] - 0.2, a['x'] + 0.2], [a['y'] + 0.12, a['y'] + 0.12], color=a['color'], lw=2.5)
        ax.plot([a['x'], a['x'] - 0.18], [a['y'] - 0.05, a['y'] - 0.28], color=a['color'], lw=2.5)
        ax.plot([a['x'], a['x'] + 0.18], [a['y'] - 0.05, a['y'] - 0.28], color=a['color'], lw=2.5)
        ax.text(a['x'], a['y'] - 0.55, a['name'], ha='center', fontsize=9.5, fontweight='bold', color=a['color'])

    # Use cases
    use_cases = [
        {"id": "uc1", "text": "UC-01: Duyệt & tìm kiếm sản phẩm", "x": 4.0, "y": 6.2, "links": [0]},
        {"id": "uc2", "text": "UC-02: Xem báo giá tỷ giá Oracle", "x": 5.5, "y": 5.5, "links": [0, 3]},
        {"id": "uc3", "text": "UC-03: Thanh toán tức thời USDC", "x": 4.2, "y": 4.7, "links": [0]},
        {"id": "uc4", "text": "UC-04: Thanh toán Escrow giữ tiền", "x": 4.2, "y": 3.9, "links": [0]},
        {"id": "uc5", "text": "UC-05: Xác nhận đã nhận hàng", "x": 4.2, "y": 3.1, "links": [0]},
        {"id": "uc6", "text": "UC-06: Mở khiếu nại (Dispute)", "x": 4.2, "y": 2.3, "links": [0]},
        {"id": "uc7", "text": "UC-07: Hủy đơn quá hạn giao", "x": 4.0, "y": 1.5, "links": [0]},
        
        {"id": "uc8", "text": "UC-08: Đăng ký & sửa cửa hàng", "x": 4.0, "y": 0.8, "links": [1]},
        {"id": "uc9", "text": "UC-09: Niêm yết sản phẩm (VND/JPY...)", "x": 6.8, "y": 2.0, "links": [1]},
        {"id": "uc10", "text": "UC-10: Cập nhật vận đơn (Shipping)", "x": 6.8, "y": 2.8, "links": [1]},
        {"id": "uc11", "text": "UC-11: Rút tiền quá hạn xác nhận", "x": 6.8, "y": 1.2, "links": [1]},

        {"id": "uc12", "text": "UC-12: Phân xử khiếu nại (Resolve)", "x": 7.0, "y": 4.5, "links": [2]},
        {"id": "uc13", "text": "UC-13: Cấu hình phí & thời hạn sàn", "x": 7.0, "y": 5.3, "links": [2]},
        {"id": "uc14", "text": "UC-14: Tạm dừng / Mở lại sàn", "x": 7.0, "y": 6.1, "links": [2]},
        {"id": "uc15", "text": "UC-15: Tự động Off-ramp ngân hàng", "x": 7.2, "y": 0.7, "links": [4]},
    ]

    for uc in use_cases:
        ellipse = patches.Ellipse((uc['x'], uc['y']), 2.4, 0.55,
                                  fc='#ffffff', ec='#2563eb', lw=1.3)
        ax.add_patch(ellipse)
        ax.text(uc['x'], uc['y'], uc['text'], ha='center', va='center', fontsize=7.6, color='#0f172a')

        for actor_idx in uc['links']:
            act = actors[actor_idx]
            # Link line
            ax.plot([act['x'], uc['x']], [act['y'], uc['y']], color='#94a3b8', lw=0.9, zorder=0)

    plt.tight_layout()
    path = os.path.join(OUT_DIR, "fig_3_2_usecase_tong_the.png")
    plt.savefig(path, bbox_inches='tight')
    plt.close()
    return path

def generate_statemachine_diagram():
    fig, ax = plt.subplots(figsize=(10, 5), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis('off')

    states = [
        {"name": "START", "x": 0.6, "y": 3.0, "type": "circle", "color": "#0f172a"},
        {"name": "None", "x": 1.8, "y": 3.0, "type": "box", "color": "#64748b"},
        {"name": "Paid\n(Đã thanh toán)", "x": 3.8, "y": 3.0, "type": "box", "color": "#2563eb"},
        {"name": "Shipped\n(Đang giao)", "x": 6.0, "y": 3.0, "type": "box", "color": "#d97706"},
        {"name": "Completed\n(Hoàn tất)", "x": 8.5, "y": 3.0, "type": "box", "color": "#16a34a"},
        {"name": "Refunded\n(Đã hoàn tiền)", "x": 3.8, "y": 0.8, "type": "box", "color": "#dc2626"},
        {"name": "Disputed\n(Khiếu nại)", "x": 6.0, "y": 0.8, "type": "box", "color": "#7c3aed"},
        {"name": "Resolved\n(Đã phân xử)", "x": 8.5, "y": 0.8, "type": "box", "color": "#0d9488"},
    ]

    for s in states:
        if s['type'] == 'circle':
            c = patches.Circle((s['x'], s['y']), 0.22, fc=s['color'], ec='none')
            ax.add_patch(c)
        else:
            b = patches.FancyBboxPatch((s['x'] - 0.75, s['y'] - 0.35), 1.5, 0.7,
                                       boxstyle="round,pad=0.1", fc="#ffffff", ec=s['color'], lw=2)
            ax.add_patch(b)
            ax.text(s['x'], s['y'], s['name'], ha='center', va='center', fontsize=8.5, fontweight='bold', color=s['color'])

    # Arrows
    def arrow(x1, y1, x2, y2, text="", rad=0.0):
        ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="->", lw=1.5, color="#1e293b",
                                    connectionstyle=f"arc3,rad={rad}"))
        if text:
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            ax.text(mx, my + 0.15, text, ha='center', fontsize=7.5, color='#1e293b', backgroundcolor='#ffffff')

    arrow(0.8, 3.0, 1.0, 3.0)
    arrow(2.55, 3.0, 3.05, 3.0, "checkout()")
    arrow(4.55, 3.0, 5.25, 3.0, "markShipped()")
    arrow(6.75, 3.0, 7.75, 3.0, "confirmDelivery()")
    arrow(4.55, 3.3, 7.75, 3.3, "instant=true (Hàng số)", rad=-0.25)
    arrow(6.75, 3.3, 7.75, 3.3, "claimPayment() (Sau 14 ngày)", rad=-0.25)

    arrow(3.8, 2.65, 3.8, 1.25, "cancelOrder()\n(Sau 7 ngày)")
    arrow(6.0, 2.65, 6.0, 1.25, "openDispute()")
    arrow(6.0, 3.4, 4.2, 1.25, "refundOrder()", rad=-0.2)
    arrow(6.75, 0.8, 7.75, 0.8, "resolveDispute()")

    plt.tight_layout()
    path = os.path.join(OUT_DIR, "fig_3_6_order_state_machine.png")
    plt.savefig(path, bbox_inches='tight')
    plt.close()
    return path

def generate_functional_decomposition():
    fig, ax = plt.subplots(figsize=(10.5, 5.8), dpi=300)
    ax.set_xlim(0, 10.5)
    ax.set_ylim(0, 5.8)
    ax.axis('off')

    # Root
    r = patches.FancyBboxPatch((3.75, 4.9), 3.0, 0.7, boxstyle="round,pad=0.1", fc="#1e3a8a", ec="#0f172a", lw=1.5)
    ax.add_patch(r)
    ax.text(5.25, 5.25, "HỆ THỐNG GLOBALMART", ha='center', va='center', fontsize=10.5, fontweight='bold', color='#ffffff')

    # Level 1 Modules
    modules = [
        {"name": "1. Quản lý Người bán\n& Sản phẩm", "x": 1.2, "y": 3.6, "subs": ["Đăng ký cửa hàng", "Niêm yết đa tiền tệ", "Cập nhật giá & kho"]},
        {"name": "2. Oracle Tỷ giá\n& Quy đổi", "x": 3.9, "y": 3.6, "subs": ["Đọc Chainlink Feed", "Chống giá cũ/âm", "Quy đổi đa tiền tệ"]},
        {"name": "3. Cổng thanh toán\n& Ký quỹ Escrow", "x": 6.6, "y": 3.6, "subs": ["Thanh toán tức thời", "Ký quỹ & giải ngân", "Phòng vệ trượt giá"]},
        {"name": "4. Tranh chấp, Off-ramp\n& Quản trị", "x": 9.3, "y": 3.6, "subs": ["Mở & phân xử tranh chấp", "Chi trả Off-ramp tự động", "Cấu hình sàn & Pause"]},
    ]

    for m in modules:
        ax.plot([5.25, m['x']], [4.9, 4.25], color="#64748b", lw=1.2)
        b = patches.FancyBboxPatch((m['x'] - 1.1, m['y'] - 0.35), 2.2, 0.7, boxstyle="round,pad=0.1", fc="#2563eb", ec="#1e40af", lw=1.2)
        ax.add_patch(b)
        ax.text(m['x'], m['y'], m['name'], ha='center', va='center', fontsize=8.5, fontweight='bold', color='#ffffff')

        # Sub items
        sy = 2.6
        for sub in m['subs']:
            ax.plot([m['x'], m['x']], [m['y'] - 0.35, sy + 0.15], color="#94a3b8", lw=0.9)
            sb = patches.FancyBboxPatch((m['x'] - 1.05, sy - 0.2), 2.1, 0.4, boxstyle="round,pad=0.08", fc="#f1f5f9", ec="#cbd5e1", lw=1.0)
            ax.add_patch(sb)
            ax.text(m['x'], sy, sub, ha='center', va='center', fontsize=7.5, color='#0f172a')
            sy -= 0.65

    plt.tight_layout()
    path = os.path.join(OUT_DIR, "fig_3_1_functional_decomposition.png")
    plt.savefig(path, bbox_inches='tight')
    plt.close()
    return path

generate_usecase_diagram()
generate_statemachine_diagram()
generate_functional_decomposition()
print("Diagrams generated successfully in", OUT_DIR)
