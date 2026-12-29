import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches

OUT_DIR = os.path.join(os.path.dirname(__file__), "diagram_output_bw")
os.makedirs(OUT_DIR, exist_ok=True)

plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['axes.edgecolor'] = '#000000'

def generate_bw_contract_interaction():
    fig, ax = plt.subplots(figsize=(10, 6), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis('off')

    ax.text(5.0, 5.6, "SƠ ĐỒ TƯƠNG TÁC GIỮA CÁC SMART CONTRACT TRONG HỆ THỐNG",
            fontsize=11.5, fontweight='bold', color='#000000', ha='center')

    # Boxes (White background, black border 1.5, black text)
    boxes = [
        {"name": "Marketplace.sol\n- Quản lý Người bán\n- Niêm yết sản phẩm\n- Escrow & Thanh toán\n- Phân xử tranh chấp", "x": 3.0, "y": 3.2, "w": 3.2, "h": 2.2},
        {"name": "PriceConverter.sol\n- Bảng mapping currencies\n- Hàm fiatToToken()\n- Hàm tokenToFiat()\n- Kiểm tra StalePrice", "x": 7.5, "y": 3.2, "w": 3.2, "h": 2.2},
        {"name": "MockERC20.sol (mUSDC)\n- Chuẩn ERC-20 (6 decimals)\n- Chuyển token safeTransfer\n- Lưu ký Escrow / Trừ kho", "x": 3.0, "y": 0.8, "w": 3.2, "h": 1.6},
        {"name": "AggregatorV3Interface\n(Chainlink Price Feeds)\n- latestRoundData()\n- Cặp tỷ giá: VND, EUR, JPY, USDC", "x": 7.5, "y": 0.8, "w": 3.2, "h": 1.6},
    ]

    for b in boxes:
        rect = patches.FancyBboxPatch((b['x'] - b['w']/2, b['y'] - b['h']/2), b['w'], b['h'],
                                      boxstyle="round,pad=0.08", fc="#ffffff", ec="#000000", lw=1.5)
        ax.add_patch(rect)
        ax.text(b['x'], b['y'], b['name'], ha='center', va='center', fontsize=8.2, color='#000000', linespacing=1.3)

    # Arrows (Black)
    def draw_arrow(x1, y1, x2, y2, text=""):
        ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="->", lw=1.3, color="#000000"))
        if text:
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            ax.text(mx, my + 0.12, text, ha='center', fontsize=7.5, color='#000000', backgroundcolor='#ffffff')

    draw_arrow(4.6, 3.2, 5.9, 3.2, "1. fiatToToken(cur, amt)")
    draw_arrow(3.0, 2.1, 3.0, 1.6, "2. safeTransferFrom / safeTransfer")
    draw_arrow(7.5, 2.1, 7.5, 1.6, "3. latestRoundData()")

    plt.tight_layout()
    path = os.path.join(OUT_DIR, "fig_4_contract_interaction_bw.png")
    plt.savefig(path, bbox_inches='tight')
    plt.close()
    return path

def generate_bw_indexer_flow():
    fig, ax = plt.subplots(figsize=(10, 5.2), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.2)
    ax.axis('off')

    ax.text(5.0, 4.8, "SƠ ĐỒ LUỒNG ĐỒNG BỘ EVENT INDEXER VÀ QUYẾT TOÁN OFF-RAMP",
            fontsize=11.5, fontweight='bold', color='#000000', ha='center')

    steps = [
        {"name": "EVM Blockchain\n(Marketplace.sol)", "x": 1.2, "y": 2.6, "w": 1.8, "h": 1.4},
        {"name": "ChainWatcher\n(queryFilter)", "x": 3.7, "y": 2.6, "w": 1.8, "h": 1.4},
        {"name": "Event Dispatcher\n(handlePaid / Settle)", "x": 6.2, "y": 2.6, "w": 1.9, "h": 1.4},
        {"name": "MockOfframp\n(tokenToFiat -> VND)", "x": 8.7, "y": 2.6, "w": 2.0, "h": 1.4},
        {"name": "In-Memory Store\n(Phục vụ REST API)", "x": 4.95, "y": 0.8, "w": 2.2, "h": 1.1},
        {"name": "Webhook Notifier\n(Gửi thông báo Merchant)", "x": 8.7, "y": 0.8, "w": 2.0, "h": 1.1},
    ]

    for s in steps:
        rect = patches.FancyBboxPatch((s['x'] - s['w']/2, s['y'] - s['h']/2), s['w'], s['h'],
                                      boxstyle="round,pad=0.06", fc="#ffffff", ec="#000000", lw=1.5)
        ax.add_patch(rect)
        ax.text(s['x'], s['y'], s['name'], ha='center', va='center', fontsize=8.0, color='#000000', linespacing=1.2)

    def draw_arrow(x1, y1, x2, y2, text=""):
        ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="->", lw=1.3, color="#000000"))
        if text:
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            ax.text(mx, my + 0.12, text, ha='center', fontsize=7.2, color='#000000', backgroundcolor='#ffffff')

    draw_arrow(2.1, 2.6, 2.8, 2.6, "Quét blocks")
    draw_arrow(4.6, 2.6, 5.25, 2.6, "Giải mã Events")
    draw_arrow(7.15, 2.6, 7.7, 2.6, "Đủ confirmations")
    draw_arrow(6.2, 1.9, 5.5, 1.35, "Cập nhật Map")
    draw_arrow(8.7, 1.9, 8.7, 1.35, "Bản ghi Payout")

    plt.tight_layout()
    path = os.path.join(OUT_DIR, "fig_4_indexer_flow_bw.png")
    plt.savefig(path, bbox_inches='tight')
    plt.close()
    return path

generate_bw_contract_interaction()
generate_bw_indexer_flow()
print("B&W Diagrams generated successfully!")
