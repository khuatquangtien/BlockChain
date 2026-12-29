import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls

DOC_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "BaoCao_Chuong6_KetLuanHuongPhatTrien.docx")

doc = docx.Document()

# ----------------- CẤU HÌNH LỀ TRANG (CHUẨN TCVN) -----------------
for section in doc.sections:
    section.top_margin = Inches(0.98)     # 2.5 cm
    section.bottom_margin = Inches(0.98)  # 2.5 cm
    section.left_margin = Inches(1.18)    # 3.0 cm
    section.right_margin = Inches(0.79)   # 2.0 cm

COLOR_BLACK = RGBColor(0, 0, 0)

normal_style = doc.styles['Normal']
normal_style.font.name = 'Times New Roman'
normal_style.font.size = Pt(13)
normal_style.font.color.rgb = COLOR_BLACK
normal_style.paragraph_format.line_spacing = 1.3
normal_style.paragraph_format.space_after = Pt(6)

# Cấu hình built-in Heading styles để Word nhận diện trên Navigation Pane
h1_style = doc.styles['Heading 1']
h1_style.font.name = 'Times New Roman'
h1_style.font.size = Pt(15)
h1_style.font.bold = True
h1_style.font.color.rgb = COLOR_BLACK

h2_style = doc.styles['Heading 2']
h2_style.font.name = 'Times New Roman'
h2_style.font.size = Pt(13.5)
h2_style.font.bold = True
h2_style.font.color.rgb = COLOR_BLACK

h3_style = doc.styles['Heading 3']
h3_style.font.name = 'Times New Roman'
h3_style.font.size = Pt(13)
h3_style.font.bold = True
h3_style.font.italic = True
h3_style.font.color.rgb = COLOR_BLACK

def set_table_all_borders(table, color="000000", sz="4"):
    tblPr = table._tbl.tblPr
    tblBorders = parse_xml(f'''
        <w:tblBorders {nsdecls("w")}>
            <w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>
            <w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>
            <w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>
            <w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>
            <w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>
            <w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>
        </w:tblBorders>
    ''')
    tblPr.append(tblBorders)

def set_cell_margins_and_white_shading(cell, top=100, bottom=100, left=120, right=120):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="FFFFFF"/>')
    tcPr.append(shd)
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('w:top', top), ('w:bottom', bottom), ('w:left', left), ('w:right', right)]:
        node = parse_xml(f'<{m} {nsdecls("w")} w:w="{val}" w:type="dxa"/>')
        tcMar.append(node)
    tcPr.append(tcMar)

def add_nav_heading(text, level):
    p = doc.add_heading(text, level=level)
    pPr = p._p.get_or_add_pPr()
    outline_node = parse_xml(f'<w:outlineLvl {nsdecls("w")} w:val="{level-1}"/>')
    pPr.append(outline_node)
    p.paragraph_format.first_line_indent = Inches(0)
    p.paragraph_format.left_indent = Inches(0)
    p.paragraph_format.keep_with_next = True
    
    if level == 1:
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(6)
        for r in p.runs:
            r.font.name = 'Times New Roman'
            r.font.size = Pt(15)
            r.font.bold = True
            r.font.color.rgb = COLOR_BLACK
    elif level == 2:
        p.paragraph_format.space_before = Pt(11)
        p.paragraph_format.space_after = Pt(4)
        for r in p.runs:
            r.font.name = 'Times New Roman'
            r.font.size = Pt(13.5)
            r.font.bold = True
            r.font.color.rgb = COLOR_BLACK
    elif level == 3:
        p.paragraph_format.space_before = Pt(9)
        p.paragraph_format.space_after = Pt(3)
        for r in p.runs:
            r.font.name = 'Times New Roman'
            r.font.size = Pt(13)
            r.font.bold = True
            r.font.italic = True
            r.font.color.rgb = COLOR_BLACK
    return p

def add_body_p(text):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.3
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Inches(0)
    p.paragraph_format.first_line_indent = Inches(0.5) # 1.27 cm
    r = p.add_run(text)
    r.font.name = 'Times New Roman'
    r.font.size = Pt(13)
    r.font.color.rgb = COLOR_BLACK
    return p

def add_caption(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Inches(0)
    r = p.add_run(text)
    r.font.name = 'Times New Roman'
    r.font.size = Pt(11)
    r.font.bold = True
    r.font.italic = True
    r.font.color.rgb = COLOR_BLACK
    return p

def format_bw_table(table, col_widths, headers, rows):
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_all_borders(table, color="000000", sz="4")

    # Header Row
    hdr_cells = table.rows[0].cells
    for i, title in enumerate(headers):
        hdr_cells[i].text = title
        set_cell_margins_and_white_shading(hdr_cells[i], top=110, bottom=110, left=120, right=120)
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Inches(0)
        p.paragraph_format.space_after = Pt(2)
        for r in p.runs:
            r.font.name = 'Times New Roman'
            r.font.size = Pt(11)
            r.font.bold = True
            r.font.color.rgb = COLOR_BLACK

    # Data Rows
    for row_data in rows:
        row_cells = table.add_row().cells
        for c_idx, val in enumerate(row_data):
            row_cells[c_idx].text = str(val)
            set_cell_margins_and_white_shading(row_cells[c_idx], top=90, bottom=90, left=120, right=120)
            p = row_cells[c_idx].paragraphs[0]
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.first_line_indent = Inches(0)
            if c_idx == 0 or len(str(val)) < 12:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            for r in p.runs:
                r.font.name = 'Times New Roman'
                r.font.size = Pt(10.5)
                r.font.color.rgb = COLOR_BLACK

    for row in table.rows:
        for idx, width in enumerate(col_widths):
            row.cells[idx].width = width

print("Khởi tạo cấu trúc Chương 6...")

# ==================== TIÊU ĐỀ ====================
p_header = doc.add_paragraph()
p_header.paragraph_format.space_before = Pt(0)
p_header.paragraph_format.space_after = Pt(12)
p_header.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_header.paragraph_format.first_line_indent = Inches(0)

r_h1 = p_header.add_run("BÁO CÁO CHUYÊN ĐỀ TỐT NGHIỆP / ĐỒ ÁN BLOCKCHAIN\n")
r_h1.font.size = Pt(13)
r_h1.font.bold = True
r_h2 = p_header.add_run("ĐỀ TÀI: XÂY DỰNG HỆ THỐNG THANH TOÁN XUYÊN BIÊN GIỚI VỚI STABLECOIN\n")
r_h2.font.size = Pt(14)
r_h2.font.bold = True

# ==================== HEADING 1: CHƯƠNG 6 ====================
add_nav_heading("Chương 6: KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN", level=1)

# ==================== 6.1 ====================
add_nav_heading("6.1. CÁC KẾT QUẢ ĐÃ ĐẠT ĐƯỢC CỦA ĐỀ TÀI", level=2)

add_nav_heading("6.1.1. Về mặt lý thuyết và mô hình giải pháp", level=3)
add_body_p("Đề tài đã hoàn thành xuất sắc mục tiêu nghiên cứu tổng quan về thực trạng thanh toán quốc tế qua mạng lưới ngân hàng đại lý SWIFT, chỉ rõ các điểm nghẽn cốt lõi về thời gian đối soát kéo dài, chi phí trung gian cao và sự thiếu minh bạch trong tỷ giá quy đổi ngoại tệ. Trên cơ sở đó, đề tài đã đề xuất thành công mô hình thanh toán kết hợp lai (Hybrid Cross-border Architecture) tận dụng sức mạnh lưu chuyển giá trị tức thời của đồng tiền ổn định Stablecoin kết hợp cùng mạng lưới Oracle phi tập trung.")

add_body_p("Mô hình lý thuyết của đề tài đã chuẩn hóa được quy trình quy đổi giá trị đa tiền tệ on-chain với cơ chế bảo toàn doanh thu cho người bán thông qua thuật toán làm tròn toán học Rounding.Ceil, đồng thời thiết kế máy trạng thái hữu hạn hoàn chỉnh cho hợp đồng ký quỹ Escrow bảo vệ quyền lợi song phương giữa người mua và người bán trong môi trường thương mại điện tử phi tín nhiệm.")

add_nav_heading("6.1.2. Về mặt sản phẩm phần mềm và thực nghiệm", level=3)
add_body_p("Về phương diện sản phẩm thực nghiệm, hệ thống sàn thương mại điện tử quốc tế GlobalMart đã được xây dựng và đóng gói hoàn chỉnh từ hợp đồng thông minh, dịch vụ backend đến giao diện người dùng. Hợp đồng PriceConverter.sol và Marketplace.sol đã vượt qua 100% các ca kiểm thử tự động, chứng minh tính bảo mật vững chắc trước các rủi ro tái xâm nhập Reentrancy, rủi ro trượt giá và rủi ro lệch giá neo của Stablecoin.")

add_body_p("Bên cạnh đó, dịch vụ Backend Indexer và module thanh toán bù trừ Off-ramp đã chứng minh khả năng tự động hóa toàn diện quy trình thanh toán: từ việc lắng nghe sự kiện chuỗi khối, chờ đủ số khối xác nhận an toàn, đến việc chuyển đổi tiền tệ sang nội tệ của người bán và phát mã tham chiếu ngân hàng. Giao diện người dùng React DApp mang lại trải nghiệm trực quan, hỗ trợ chế độ demo tích hợp sẵn giúp bất kỳ người dùng nào cũng có thể trải nghiệm toàn trình hệ thống một cách mượt mà.")

# Bảng 6.1: Tổng kết mức độ hoàn thành
headers_6_1 = ["Mục tiêu kỹ thuật ban đầu", "Giải pháp cài đặt thực tế", "Mức độ hoàn thành", "Đánh giá chất lượng"]
widths_6_1 = [Inches(1.8), Inches(2.2), Inches(1.3), Inches(1.8)]
rows_6_1 = [
    ["Chuyển đổi ngoại tệ tự động", "PriceConverter tích hợp Chainlink AggregatorV3", "100% Hoàn thành", "Tính toán chính xác, có cơ chế chống stale price."],
    ["Thanh toán tức thời bằng Stablecoin", "Marketplace checkout(instant=true)", "100% Hoàn thành", "Giải ngân tiền ngay lập tức cho hàng hóa số."],
    ["Lưu ký bảo vệ người mua (Escrow)", "Marketplace checkout(instant=false)", "100% Hoàn thành", "Khóa tiền on-chain, hỗ trợ nhận hàng/hủy đơn."],
    ["Cơ chế phân xử khiếu nại tranh chấp", "resolveDispute() phân chia % tiền", "100% Hoàn thành", "Admin phân xử công bằng, bảo toàn tài sản."],
    ["Đồng bộ trạng thái ngoài chuỗi", "Backend Indexer theo dõi Event RPC", "100% Hoàn thành", "Tái lập timeline chi tiết từng mã băm giao dịch."],
    ["Thanh toán bù trừ nội tệ Off-ramp", "Module settlement.js quy đổi & trừ phí", "100% Hoàn thành", "Mô phỏng ngân hàng chi trả VNĐ/JPY/EUR."]
]
t1 = doc.add_table(rows=1, cols=4)
format_bw_table(t1, widths_6_1, headers_6_1, rows_6_1)
add_caption("Bảng 6.1: Bảng tổng kết mức độ hoàn thành các mục tiêu kỹ thuật của đề tài")

# ==================== 6.2 ====================
add_nav_heading("6.2. NHỮNG HẠN CHẾ CÒN TỒN TẠI", level=2)

add_nav_heading("6.2.1. Phụ thuộc vào tính thanh khoản của đối tác Off-ramp", level=3)
add_body_p("Mặc dù quy trình thanh toán on-chain diễn ra phi tập trung và gần như tức thời, giai đoạn chuyển đổi ngược từ Stablecoin sang tiền định danh nội địa (Off-ramp) tại từng quốc gia vẫn phụ thuộc vào năng lực thanh khoản và khung pháp lý của các đối tác ngân hàng hoặc cổng tài chính địa phương. Nếu đối tác gặp sự cố nghẽn mạng ngân hàng hoặc thiếu hụt dòng tiền fiat, thời gian người bán nhận được tiền thực tế tại ngân hàng có thể bị chậm trễ.")

add_nav_heading("6.2.2. Chi phí phí gas trên mạng chính và trải nghiệm người dùng Web3", level=3)
add_body_p("Nếu triển khai trực tiếp trên mạng chính Ethereum Layer 1, chi phí phí gas có thể biến động mạnh trong những thời điểm mạng lưới tắc nghẽn, làm giảm hiệu quả kinh tế đối với các giao dịch mua sắm giá trị nhỏ. Ngoài ra, việc người dùng vẫn cần sở hữu đồng tiền cơ sở (như ETH) để trả phí gas giao dịch và phải thực hiện bước phê duyệt token (approve) riêng biệt vẫn tạo ra rào cản nhất định đối với những người tiêu dùng phổ thông chưa từng tiếp xúc với ví tiền mã hóa.")

# ==================== 6.3 ====================
add_nav_heading("6.3. HƯỚNG PHÁT TRIỂN TRONG TƯƠNG LAI", level=2)

add_nav_heading("6.3.1. Triển khai mở rộng đa chuỗi và giải pháp Layer 2 Rollups", level=3)
add_body_p("Hướng phát triển trước tiên là đưa toàn bộ hệ thống hợp đồng thông minh triển khai chính thức lên các mạng mở rộng Layer 2 như Arbitrum One, Optimism hoặc Base. Việc tận dụng công nghệ đóng gói giao dịch Rollup sẽ giảm chi phí phí gas thực thi xuống mức dưới 0.01 USD cho mỗi đơn hàng và nâng tốc độ xác nhận giao dịch lên dưới 1 giây, biến hệ thống thành giải pháp thanh toán bán lẻ cạnh tranh trực tiếp với thẻ tín dụng quốc tế Visa và Mastercard.")

add_nav_heading("6.3.2. Ứng dụng trừu tượng hóa tài khoản Account Abstraction ERC-4337", level=3)
add_body_p("Nhằm xóa bỏ hoàn toàn rào cản trải nghiệm Web3 cho người dùng đại trà, hệ thống định hướng tích hợp tiêu chuẩn trừu tượng hóa tài khoản ERC-4337 kết hợp cùng trạm chi trả phí hộ Paymaster. Khi đó, người mua hàng có thể thanh toán trực tiếp phí gas bằng chính đồng Stablecoin mUSDC hoặc được doanh nghiệp bán hàng tài trợ miễn phí gas hoàn toàn. Người dùng cũng có thể đăng nhập ví tiện lợi thông qua tài khoản Google hoặc Apple Passkey (Social Recovery) mà không cần phải ghi nhớ chuỗi 12 từ bảo mật phức tạp.")

add_nav_heading("6.3.3. Tích hợp giao thức định tuyến thanh toán liên chuỗi Chainlink CCIP", level=3)
add_body_p("Trong bối cảnh hệ sinh thái tài sản số ngày càng phân mảnh, việc tích hợp giao thức tương tác liên chuỗi Chainlink Cross-Chain Interoperability Protocol (CCIP) sẽ cho phép khách hàng thanh toán bằng bất kỳ đồng tiền ổn định nào trên chuỗi khối bất kỳ (ví dụ thanh toán USDT trên mạng Polygon hoặc USDC trên mạng Avalanche), sau đó giao thức tự động chuyển dịch giá trị xuyên chuỗi để người bán nhận đúng đồng Stablecoin mong muốn trên chuỗi mục tiêu, hiện thực hóa tầm nhìn thanh toán toàn cầu thực sự không biên giới.")

# ==================== HEADING 1: TÀI LIỆU THAM KHẢO ====================
add_nav_heading("TÀI LIỆU THAM KHẢO", level=1)

refs = [
    "[1] Bank for International Settlements (BIS) (2020), Enhancing cross-border payments: building blocks of a global roadmap, CPMI Papers No 149.",
    "[2] Chainlink Documentation (2024), Decentralized Data Feeds and AggregatorV3Interface Specification, https://docs.chain.link/data-feeds.",
    "[3] Circle Internet Financial (2023), USDC: The digital dollar for the global economy, Whitepaper, https://www.circle.com/en/usdc.",
    "[4] Ethereum Improvement Proposals (EIPs), EIP-20: Token Standard, https://eips.ethereum.org/EIPS/eip-20.",
    "[5] Ethereum Improvement Proposals (EIPs), EIP-4337: Account Abstraction Using Alt Mempool, https://eips.ethereum.org/EIPS/eip-4337.",
    "[6] Hardhat Foundation (2024), Hardhat: Ethereum development environment for professionals, https://hardhat.org/docs.",
    "[7] OpenZeppelin Contracts (2024), ReentrancyGuard, SafeERC20 and Pausable Security Patterns v5.0, https://docs.openzeppelin.com/contracts.",
    "[8] Satoshi Nakamoto (2008), Bitcoin: A Peer-to-Peer Electronic Cash System, https://bitcoin.org/bitcoin.pdf.",
    "[9] Vitalik Buterin (2014), Ethereum: A Next-Generation Smart Contract and Decentralized Application Platform, Ethereum Whitepaper."
]

for ref in refs:
    p_ref = doc.add_paragraph()
    p_ref.paragraph_format.line_spacing = 1.2
    p_ref.paragraph_format.space_after = Pt(4)
    p_ref.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_ref.paragraph_format.first_line_indent = Inches(0)
    p_ref.paragraph_format.left_indent = Inches(0.4)
    r_ref = p_ref.add_run(ref)
    r_ref.font.name = 'Times New Roman'
    r_ref.font.size = Pt(12)
    r_ref.font.color.rgb = COLOR_BLACK

# Lưu file với fallback
try:
    doc.save(DOC_PATH)
    print("BaoCao_Chuong6_KetLuanHuongPhatTrien.docx generated successfully at:", DOC_PATH)
except PermissionError:
    fallback_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "BaoCao_Chuong6_KetLuanHuongPhatTrien_CapNhat.docx")
    doc.save(fallback_path)
    print("Tập tin gốc đang mở trong Word. Đã lưu tại fallback:", fallback_path)
