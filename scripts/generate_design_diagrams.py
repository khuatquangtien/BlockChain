import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches

OUT_DIR = os.path.join(os.path.dirname(__file__), "diagram_output")
os.makedirs(OUT_DIR, exist_ok=True)

plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['axes.edgecolor'] = '#94a3b8'

def generate_system_architecture():
    fig, ax = plt.subplots(figsize=(11, 7.5), dpi=300)
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 7.5)
    ax.axis('off')

    # Title Box
    ax.text(5.5, 7.1, "KIẾN TRÚC TỔNG THỂ HỆ THỐNG GLOBALMART (3 TẦNG)",
            fontsize=13, fontweight='bold', color='#1e3a8a', ha='center')

    # Tier 1: Presentation Tier (Frontend DApp)
    r1 = patches.FancyBboxPatch((0.5, 4.8), 10.0, 1.9, boxstyle="round,pad=0.15",
                                fc="#eff6ff", ec="#3b82f6", lw=1.8)
    ax.add_patch(r1)
    ax.text(0.8, 6.45, "1. TẦNG TRÌNH DIỄN (FRONTEND DAPP - REACT + VITE + ETHERS.JS V6)",
            fontsize=10, fontweight='bold', color='#1e3a8a')

    f_comps = [
        {"name": "Trang Cửa hàng\n(Shop & Quotes)", "x": 1.8, "y": 5.4},
        {"name": "Quản lý Đơn hàng\n& Escrow (Orders)", "x": 4.2, "y": 5.4},
        {"name": "Kênh Người bán\n(Seller Dashboard)", "x": 6.6, "y": 5.4},
        {"name": "Giám sát Oracle\n& Admin Panel", "x": 9.0, "y": 5.4},
    ]
    for c in f_comps:
        b = patches.FancyBboxPatch((c['x']-1.05, c['y']-0.4), 2.1, 0.8, boxstyle="round,pad=0.08",
                                   fc="#ffffff", ec="#60a5fa", lw=1.2)
        ax.add_patch(b)
        ax.text(c['x'], c['y'], c['name'], ha='center', va='center', fontsize=8.5, color='#0f172a', fontweight='bold')

    # Tier 2: Application / Services Tier (Node.js & Indexer)
    r2 = patches.FancyBboxPatch((0.5, 2.5), 10.0, 1.9, boxstyle="round,pad=0.15",
                                fc="#f8fafc", ec="#64748b", lw=1.8)
    ax.add_patch(r2)
    ax.text(0.8, 4.15, "2. TẦNG TRUNG GIAN DỊCH VỤ (BACKEND INDEXER & INTEGRATION - NODE.JS / EXPRESS)",
            fontsize=10, fontweight='bold', color='#334155')

    b_comps = [
        {"name": "REST API Server\n(/api/products, orders)", "x": 1.8, "y": 3.1},
        {"name": "Blockchain Indexer\n(Lắng nghe & đồng bộ sự kiện)", "x": 4.5, "y": 3.1},
        {"name": "Mock Off-ramp Engine\n(Quy đổi & chi trả ngân hàng)", "x": 7.3, "y": 3.1},
        {"name": "Webhook Notifier\n(Báo trạng thái)", "x": 9.5, "y": 3.1},
    ]
    for c in b_comps:
        w = 2.4 if "Indexer" in c['name'] else 2.2 if "Off-ramp" in c['name'] else 1.7
        b = patches.FancyBboxPatch((c['x']-w/2, c['y']-0.4), w, 0.8, boxstyle="round,pad=0.08",
                                   fc="#ffffff", ec="#94a3b8", lw=1.2)
        ax.add_patch(b)
        ax.text(c['x'], c['y'], c['name'], ha='center', va='center', fontsize=8.2, color='#0f172a', fontweight='bold')

    # Tier 3: Decentralized Blockchain Tier (Smart Contracts on EVM)
    r3 = patches.FancyBboxPatch((0.5, 0.3), 10.0, 1.8, boxstyle="round,pad=0.15",
                                fc="#f0fdf4", ec="#16a34a", lw=1.8)
    ax.add_patch(r3)
    ax.text(0.8, 1.85, "3. TẦNG CHUỖI KHỐI & HỢP ĐỒNG THÔNG MINH (EVM BLOCKCHAIN - SOLIDITY)",
            fontsize=10, fontweight='bold', color='#166534')

    sc_comps = [
        {"name": "Marketplace.sol\n(Sàn TMĐT, Escrow & Phân xử)", "x": 2.2, "y": 0.95, "color": "#16a34a"},
        {"name": "PriceConverter.sol\n(Quy đổi ngoại tệ on-chain)", "x": 5.0, "y": 0.95, "color": "#2563eb"},
        {"name": "Chainlink Data Feeds\n(AggregatorV3Interface)", "x": 7.6, "y": 0.95, "color": "#7c3aed"},
        {"name": "MockERC20.sol\n(mUSDC Stablecoin)", "x": 9.6, "y": 0.95, "color": "#059669"},
    ]
    for c in sc_comps:
        w = 2.4 if "Marketplace" in c['name'] else 2.2 if "PriceConverter" in c['name'] else 1.8
        b = patches.FancyBboxPatch((c['x']-w/2, c['y']-0.4), w, 0.8, boxstyle="round,pad=0.08",
                                   fc="#ffffff", ec=c['color'], lw=1.4)
        ax.add_patch(b)
        ax.text(c['x'], c['y'], c['name'], ha='center', va='center', fontsize=8.2, color='#0f172a', fontweight='bold')

    # Flow arrows
    # Frontend -> Backend
    ax.annotate('', xy=(1.8, 3.55), xytext=(1.8, 4.95),
                arrowprops=dict(arrowstyle="<->", lw=1.5, color="#2563eb"))
    ax.text(2.1, 4.25, "HTTP REST API / JSON", fontsize=7.5, color='#2563eb')

    # Frontend -> Blockchain
    ax.annotate('', xy=(3.8, 1.4), xytext=(3.8, 4.95),
                arrowprops=dict(arrowstyle="->", lw=1.8, color="#059669", ls="--"))
    ax.text(4.0, 4.6, "JSON-RPC / MetaMask / Ký giao dịch", fontsize=7.5, color='#059669', fontweight='bold')

    # Backend Indexer <-> Blockchain
    ax.annotate('', xy=(5.2, 1.4), xytext=(5.2, 2.65),
                arrowprops=dict(arrowstyle="<->", lw=1.5, color="#16a34a"))
    ax.text(5.4, 2.05, "Lắng nghe Events & queryFilter", fontsize=7.5, color='#16a34a')

    # Marketplace -> PriceConverter -> Chainlink
    ax.annotate('', xy=(3.8, 0.95), xytext=(3.45, 0.95),
                arrowprops=dict(arrowstyle="->", lw=1.5, color="#1e3a8a"))
    ax.annotate('', xy=(6.6, 0.95), xytext=(6.15, 0.95),
                arrowprops=dict(arrowstyle="->", lw=1.5, color="#7c3aed"))

    plt.tight_layout()
    path = os.path.join(OUT_DIR, "fig_3_architecture.png")
    plt.savefig(path, bbox_inches='tight')
    plt.close()
    return path

def generate_sequence_diagram():
    fig, ax = plt.subplots(figsize=(11, 7.5), dpi=300)
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 7.5)
    ax.axis('off')

    ax.text(5.5, 7.1, "BIỂU ĐỒ TUẦN TỰ: LUỒNG THANH TOÁN KÝ QUỸ (ESCROW) VÀ QUYẾT TOÁN OFF-RAMP",
            fontsize=11.5, fontweight='bold', color='#1e3a8a', ha='center')

    lifelines = [
        {"name": "Khách hàng\n(Buyer)", "x": 1.0},
        {"name": "Giao diện\n(Frontend)", "x": 2.8},
        {"name": "Marketplace\n(Contract)", "x": 4.8},
        {"name": "PriceConverter\n& Chainlink", "x": 6.8},
        {"name": "Backend\nIndexer", "x": 8.6},
        {"name": "Người bán &\nNgân hàng", "x": 10.2},
    ]

    for line in lifelines:
        b = patches.FancyBboxPatch((line['x']-0.7, 6.2), 1.4, 0.6, boxstyle="round,pad=0.08",
                                   fc="#1e3a8a", ec="#0f172a", lw=1.0)
        ax.add_patch(b)
        ax.text(line['x'], 6.5, line['name'], ha='center', va='center', fontsize=7.8, color='#ffffff', fontweight='bold')
        ax.plot([line['x'], line['x']], [6.2, 0.4], color='#cbd5e1', lw=1.2, ls=":")

    def msg(y, x1, x2, text, color="#0f172a", ls="-"):
        ax.annotate('', xy=(x2, y), xytext=(x1, y),
                    arrowprops=dict(arrowstyle="->", lw=1.3, color=color, ls=ls))
        mx = (x1 + x2) / 2
        ax.text(mx, y + 0.1, text, ha='center', fontsize=7.2, color=color, fontweight='bold', backgroundcolor='#ffffff')

    msg(5.8, 1.0, 2.8, "1. Bấm 'Mua ngay bằng USDC'")
    msg(5.4, 2.8, 4.8, "2. quote(productId, qty)")
    msg(5.0, 4.8, 6.8, "3. fiatToToken(cur, fiatAmt)")
    msg(4.6, 6.8, 4.8, "4. Trả về tokenAmount & fee", color="#64748b", ls="--")
    msg(4.2, 4.8, 2.8, "5. Hiển thị báo giá chính xác", color="#64748b", ls="--")

    msg(3.7, 1.0, 4.8, "6. Ký checkout(productId, qty, maxToken)", color="#059669")
    msg(3.2, 4.8, 4.8, "Khóa USDC vào Escrow, phát OrderPaid", color="#059669")
    msg(2.7, 4.8, 8.6, "7. Bắt sự kiện OrderPaid", color="#2563eb", ls="--")

    msg(2.2, 10.2, 4.8, "8. Người bán giao hàng: markShipped(tracking)")
    msg(1.7, 1.0, 4.8, "9. Khách nhận hàng: confirmDelivery(orderId)", color="#16a34a")
    msg(1.2, 4.8, 10.2, "10. Giải ngân USDC cho Người bán (OrderCompleted)", color="#16a34a")

    msg(0.7, 8.6, 10.2, "11. Bắt OrderCompleted -> Off-ramp chi trả VNĐ vào Ngân hàng", color="#ea580c")

    plt.tight_layout()
    path = os.path.join(OUT_DIR, "fig_3_sequence_escrow.png")
    plt.savefig(path, bbox_inches='tight')
    plt.close()
    return path

generate_system_architecture()
generate_sequence_diagram()
print("Design diagrams generated successfully!")
