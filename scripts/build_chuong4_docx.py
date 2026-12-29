import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls

DOC_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "BaoCao_Chuong4_CaiDatHeThong.docx")
IMG_DIR = os.path.join(os.path.dirname(__file__), "diagram_output_bw")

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

def add_image_block(img_filename, caption_text, width_inches=6.0):
    img_path = os.path.join(IMG_DIR, img_filename)
    if os.path.exists(img_path):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.first_line_indent = Inches(0)
        p_img.paragraph_format.space_before = Pt(6)
        p_img.paragraph_format.space_after = Pt(2)
        p_img.add_run().add_picture(img_path, width=Inches(width_inches))
        add_caption(caption_text)
    else:
        print(f"Cảnh báo: Không tìm thấy hình ảnh tại {img_path}")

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

print("Khởi tạo cấu trúc Chương 4 hoàn chỉnh...")

# ==================== TIÊU ĐỀ BÁO CÁO ====================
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

# ==================== HEADING 1: CHƯƠNG 4 ====================
add_nav_heading("Chương 4: CÀI ĐẶT HỆ THỐNG", level=1)

# ==================== 4.1 ====================
add_nav_heading("4.1. MÔI TRƯỜNG PHÁT TRIỂN VÀ CẤU HÌNH HỆ THỐNG", level=2)

add_nav_heading("4.1.1. Cấu hình môi trường Node.js và Hardhat", level=3)
add_body_p("Quá trình hiện thực hóa hệ thống GlobalMart được thiết lập trên nền tảng môi trường phát triển hiện đại dựa trên công nghệ Node.js phiên bản 20 trở lên, tận dụng tối đa tính năng nạp biến môi trường tự động không cần phụ thuộc thư viện ngoài thông qua cờ môi trường chuyên dụng. Khung phát triển Hardhat phiên bản 2.29 được lựa chọn làm môi trường trung tâm phục vụ việc biên dịch, chạy mạng chuỗi khối mô phỏng cục bộ và thực thi các bộ kiểm thử tự động.")

add_body_p("Cấu hình biên dịch hợp đồng thông minh trong tập tin hardhat.config.js được thiết lập sử dụng trình biên dịch Solidity phiên bản 0.8.24 với mục tiêu máy ảo Paris EVM. Để tối ưu hóa chi phí phí gas và hỗ trợ các thuật toán xử lý dữ liệu phức tạp trong hợp đồng chuyển đổi tỷ giá, hệ thống kích hoạt tính năng trung gian biểu diễn viaIR kết hợp cùng trình tối ưu hóa với tham số optimizer 200 runs. Mạng lưới được thiết lập mặc định trỏ tới nút mạng cục bộ tại địa chỉ cổng 8545 với mã định danh chainId 31337, đồng thời hỗ trợ sẵn cấu hình mạng thử nghiệm công khai Ethereum Sepolia thông qua biến môi trường bảo mật.")

# Bảng 4.1
headers_4_1 = ["Thành phần công nghệ", "Phiên bản sử dụng", "Mục đích và vai trò trong hệ thống"]
widths_4_1 = [Inches(2.2), Inches(1.5), Inches(3.4)]
rows_4_1 = [
    ["Node.js Runtime", "v20.6.0+", "Môi trường thực thi JavaScript phía máy chủ cho Backend và các script tự động."],
    ["Hardhat Framework", "v2.29.1", "Khung phát triển, biên dịch Smart Contract và chạy mạng cục bộ EVM."],
    ["OpenZeppelin Contracts", "v5.6.1", "Bộ thư viện chuẩn công nghiệp cung cấp các mẫu bảo mật ReentrancyGuard, SafeERC20."],
    ["Chainlink Contracts", "v1.4.0 (Interface)", "Cung cấp giao diện chuẩn AggregatorV3Interface kết nối nguồn dữ liệu Oracle."],
    ["Ethers.js Library", "v6.17.0", "Thư viện JavaScript tương tác JSON-RPC giữa Frontend/Backend với Smart Contract."],
    ["Express Web Framework", "v4.22.3", "Khung ứng dụng máy chủ cung cấp hệ thống REST API và dịch vụ Webhook Notifier."],
    ["React.js & Vite", "React 18 / Vite 5", "Nền tảng xây dựng giao diện người dùng Single Page Application với tốc độ cao."]
]
t1 = doc.add_table(rows=1, cols=3)
format_bw_table(t1, widths_4_1, headers_4_1, rows_4_1)
add_caption("Bảng 4.1: Danh mục các công cụ, phiên bản và thư viện sử dụng trong hệ thống")

add_nav_heading("4.1.2. Kịch bản triển khai và khởi tạo dữ liệu mẫu tự động", level=3)
add_body_p("Để tự động hóa hoàn toàn quy trình khởi chạy phức tạp của một ứng dụng phi tập trung, hệ thống xây dựng kịch bản triển khai thông minh tại tập tin scripts/deploy.js kết hợp bộ khởi động một lệnh scripts/dev.js. Kịch bản này khi thực thi sẽ tự động tiến hành triển khai lần lượt: hợp đồng giả lập tỷ giá MockV3Aggregator cho các cặp tiền tệ, hợp đồng chuyển đổi tỷ giá PriceConverter, hợp đồng đồng tiền ổn định giả lập MockERC20 đại diện cho mUSDC và hợp đồng sàn thương mại điện tử Marketplace.")

add_body_p("Sau khi hoàn tất việc triển khai các hợp đồng lên chuỗi, hàm seed() trong kịch bản deploy.js sẽ tự động lấy các cặp khóa bí mật của các tài khoản thử nghiệm trên Hardhat để gửi các giao dịch thật lên chuỗi khối nhằm nạp sẵn dữ liệu ban đầu cho hệ thống. Dữ liệu này bao gồm việc cấp phát 10.000 mUSDC cho các tài khoản khách hàng, đăng ký thông tin hợp pháp cho 3 doanh nghiệp tại Việt Nam, Nhật Bản, Pháp và niêm yết 9 sản phẩm mẫu đại diện cho cả hai nhóm hàng vật lý và hàng nội dung số. Toàn bộ địa chỉ hợp đồng và thông tin triển khai sau đó được lưu tự động vào tệp cấu hình JSON tại thư mục deployments để Backend và Frontend cùng đồng bộ đọc dữ liệu.")

# Bảng 4.2
headers_4_2 = ["Chỉ số tài khoản", "Vai trò mô phỏng", "Địa chỉ ví công khai (Public Address)", "Tiền tệ / Số dư"]
widths_4_2 = [Inches(1.3), Inches(1.8), Inches(2.6), Inches(1.4)]
rows_4_2 = [
    ["Tài khoản #0", "Quản trị viên (Admin)", "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266", "ETH (Gas)"],
    ["Tài khoản #1", "Ví nhận phí sàn (Treasury)", "0x70997970C51812dc3A010C7d01b50e0d17dc79C8", "Nhận phí USDC"],
    ["Tài khoản #2", "Người bán Việt Nam", "0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC", "Nội tệ: VNĐ"],
    ["Tài khoản #3", "Người bán Nhật Bản", "0x90F79bf6EB2c4f870365E785982E1f101E93b906", "Nội tệ: JPY"],
    ["Tài khoản #4", "Khách hàng Hoa Kỳ", "0x15d34AAf54267DB7D7c367839AAf71A00a2C6A65", "10.000 mUSDC"],
    ["Tài khoản #5", "Khách hàng CHLB Đức", "0x9965507D1a55bcC2695C58ba16FB37d819B0A4dc", "10.000 mUSDC"],
    ["Tài khoản #6", "Người bán Cộng hòa Pháp", "0x976EA74026E726554dB657fA54763abd0C3a0aa9", "Nội tệ: EUR"]
]
t2 = doc.add_table(rows=1, cols=4)
format_bw_table(t2, widths_4_2, headers_4_2, rows_4_2)
add_caption("Bảng 4.2: Danh mục tài khoản thử nghiệm và phân công vai trò trong hệ thống")

# ==================== 4.2 ====================
add_nav_heading("4.2. CÀI ĐẶT CÁC HỢP ĐỒNG THÔNG MINH (SMART CONTRACTS)", level=2)

add_nav_heading("4.2.1. Cài đặt hợp đồng quy đổi tỷ giá PriceConverter.sol", level=3)
add_body_p("Hợp đồng PriceConverter.sol chịu trách nhiệm giải quyết yêu cầu kỹ thuật trọng tâm của đề tài là chuyển đổi tiền tệ thông qua Oracle tỷ giá. Hợp đồng khai báo cấu trúc dữ liệu Currency lưu trữ địa chỉ giao diện AggregatorV3Interface feed, số chữ số thập phân decimals, thời gian trễ tối đa maxStaleness và trạng thái kích hoạt enabled. Bảng ánh xạ currencies cho phép quản trị viên linh hoạt bổ sung hoặc vô hiệu hóa bất kỳ loại tiền tệ pháp định nào trong tương lai.")

add_body_p("Để đảm bảo dữ liệu tỷ giá luôn luôn tin cậy và không bị thao túng, hàm nội bộ _read(AggregatorV3Interface feed, uint32 maxStaleness) thực hiện gọi hàm latestRoundData() và kiểm tra đồng thời ba điều kiện an toàn: giá trị answer trả về phải lớn hơn 0, số vòng answeredInRound không nhỏ hơn roundId và khoảng thời gian chênh lệch giữa block.timestamp với updatedAt không được vượt quá maxStaleness. Nếu bất kỳ điều kiện nào bị vi phạm, hợp đồng lập tức hủy giao dịch bằng các lỗi tùy chỉnh StalePrice hoặc InvalidPrice.")

add_body_p("Hàm fiatToToken(bytes32 code, uint256 amount) thực hiện chuyển đổi số tiền nội tệ sang lượng token Stablecoin tương ứng. Thuật toán quy đổi trước tiên tính toán giá trị tương đương sang Đô la Mỹ với độ chính xác 18 chữ số thập phân thông qua hàm toUsdWad(), sau đó nhân với tỷ giá của đồng Stablecoin đọc từ stablecoinFeed. Việc chia số nguyên được thực hiện thông qua hàm Math.mulDiv với cờ làm tròn Rounding.Ceil, bảo đảm nguyên tắc bảo toàn tài sản: số lượng Stablecoin làm tròn lên giúp người bán không bao giờ bị thâm hụt doanh thu khi quy đổi tiền tệ.")

# Chèn Hình 4.1
add_image_block("fig_4_contract_interaction_bw.png", "Hình 4.1: Sơ đồ tương tác giữa các Smart Contract trong quá trình quy đổi và thanh toán", width_inches=6.2)

add_nav_heading("4.2.2. Cài đặt hợp đồng sàn và cổng thanh toán Marketplace.sol", level=3)
add_body_p("Hợp đồng Marketplace.sol là trung tâm điều phối toàn bộ các hoạt động thương mại điện tử, thanh toán và ký quỹ. Hợp đồng cài đặt hàm quote(uint256 productId, uint256 quantity) cho phép người mua truy vấn trực tiếp số tiền nội tệ fiatAmount, số Stablecoin cần trả tokenAmount và mức phí sàn khấu trừ fee. Hàm này hoạt động hoàn toàn ở chế độ view không tiêu tốn phí gas của người dùng khi chỉ thực hiện đọc dữ liệu.")

add_body_p("Hàm thanh toán checkout(uint256 productId, uint256 quantity, uint256 maxTokenAmount) được bảo vệ nghiêm ngặt bằng các bộ điều chỉnh whenNotPaused và nonReentrant. Hàm thực hiện kiểm tra tồn kho, đảm bảo người mua không tự mua hàng của chính mình (MP: SELF_PURCHASE), kiểm tra biên độ trượt giá tokenAmount <= maxTokenAmount và trừ số lượng kho hàng. Đối với các sản phẩm nội dung số (instant = true), hàm tự động gọi hàm nội bộ _release() để chuyển tiền ngay lập tức cho người bán và phát ra sự kiện OrderCompleted. Đối với hàng hóa vật lý thông thường, số tiền tokenAmount được chuyển vào lưu ký an toàn tại địa chỉ hợp đồng và đơn hàng được thiết lập trạng thái Paid.")

add_body_p("Vòng đời ký quỹ của đơn hàng vật lý được hoàn thiện qua các hàm chuyên biệt: người bán gọi markShipped() để cập nhật mã vận đơn tracking; người mua khi nhận được hàng gọi confirmDelivery() để giải ngân cho người bán; trường hợp người mua không chịu xác nhận sau thời hạn confirmWindow (14 ngày), người bán có quyền gọi claimPayment() để tự giải ngân; ngược lại nếu người bán không giao hàng sau shippingWindow (7 ngày), người mua có quyền gọi cancelOrder() để nhận lại 100% tiền và khôi phục lại tồn kho. Khi có tranh chấp phát sinh, khách hàng gọi openDispute() để đưa đơn vào trạng thái Disputed, và chủ sở hữu hợp đồng là người duy nhất có thẩm quyền gọi resolveDispute() để phân chia tỷ lệ hoàn tiền công bằng giữa hai bên.")

# Bảng 4.3
headers_4_3 = ["Tên hàm cốt lõi", "Quyền hạn gọi hàm", "Bộ điều chỉnh (Modifiers)", "Chức năng và ý nghĩa kỹ thuật"]
widths_4_3 = [Inches(1.8), Inches(1.5), Inches(1.8), Inches(2.0)]
rows_4_3 = [
    ["registerSeller()", "Bất kỳ người dùng", "Không", "Đăng ký thông tin cửa hàng và tiền tệ thụ hưởng on-chain."],
    ["listProduct()", "Người bán", "whenNotPaused", "Niêm yết sản phẩm mới bằng đồng nội tệ (VND/JPY/EUR)."],
    ["quote()", "Bất kỳ người dùng", "view", "Đọc Chainlink Oracle và tính số USDC thanh toán chính xác."],
    ["checkout()", "Khách hàng", "whenNotPaused, nonReentrant", "Thanh toán USDC, trừ tồn kho; hỗ trợ tức thời hoặc ký quỹ."],
    ["markShipped()", "Người bán của đơn", "Không", "Cập nhật mã vận đơn và mốc thời gian giao hàng shippedAt."],
    ["confirmDelivery()", "Người mua của đơn", "nonReentrant", "Xác nhận đã nhận hàng; giải ngân USDC cho người bán."],
    ["claimPayment()", "Người bán của đơn", "nonReentrant", "Tự nhận tiền khi khách hàng không xác nhận quá 14 ngày."],
    ["cancelOrder()", "Người mua của đơn", "nonReentrant", "Khách hủy đơn hoàn tiền khi người bán không giao quá 7 ngày."],
    ["openDispute()", "Người mua của đơn", "Không", "Mở khiếu nại chất lượng hàng hóa; khóa quyền giải ngân."],
    ["resolveDispute()", "Chỉ Admin (Owner)", "onlyOwner, nonReentrant", "Phân xử tranh chấp, phân chia % USDC cho hai phía."]
]
t3 = doc.add_table(rows=1, cols=4)
format_bw_table(t3, widths_4_3, headers_4_3, rows_4_3)
add_caption("Bảng 4.3: Danh mục các hàm nghiệp vụ cốt lõi trong Smart Contract Marketplace")

add_nav_heading("4.2.3. Cài đặt các hợp đồng giả lập MockERC20 và MockV3Aggregator", level=3)
add_body_p("Do đặc thù một số cặp tỷ giá tiền pháp định như VND/USD chưa có nguồn cấp dữ liệu công khai chính thức trên mạng thử nghiệm công cộng của Chainlink, hệ thống triển khai hợp đồng MockV3Aggregator.sol tuân thủ 100% chữ ký hàm của chuẩn AggregatorV3Interface. Hợp đồng này cho phép khởi tạo giá trị tỷ giá ban đầu với số chữ số thập phân chuẩn là 8, đồng thời cung cấp hàm updateAnswer() giúp người kiểm thử có thể chủ động mô phỏng các kịch bản biến động tỷ giá hoặc kịch bản đồng Stablecoin bị lệch giá neo (depeg) ngay trong quá trình trình diễn hệ thống.")

add_body_p("Tương tự, hợp đồng MockERC20.sol được triển khai để đại diện cho đồng tiền ổn định mUSDC với số chữ số thập phân chuẩn là 6. Hợp đồng cung cấp hàm mint() công khai cho phép tạo tiền thử nghiệm tự do trên môi trường cục bộ, giúp bất kỳ người dùng nào tham gia thử nghiệm cũng có thể lấy tiền thông qua nút Faucet trên giao diện để trải nghiệm quy trình mua sắm mà không cần nạp tiền thực tế.")

# ==================== 4.3 ====================
add_nav_heading("4.3. CÀI ĐẶT HỆ THỐNG DỊCH VỤ BACKEND VÀ INDEXER", level=2)

add_nav_heading("4.3.1. Cài đặt dịch vụ đồng bộ sự kiện chuỗi khối (Indexer)", level=3)
add_body_p("Dịch vụ Indexer được hiện thực hóa trong tệp backend/src/indexer.js dưới dạng một lớp hướng đối tượng hoàn chỉnh. Khi khởi động, lớp Indexer kết nối với nút mạng RPC thông qua lớp JsonRpcProvider của thư viện Ethers.js. Thuật toán lập chỉ mục định kỳ thực thi phương thức poll(): trước hết kiểm tra số khối hiện tại latestBlock, nếu xuất hiện các khối mới thì sử dụng hàm queryFilter('*', nextBlock, latest) để lấy toàn bộ các sự kiện được hợp đồng Marketplace phát ra.")

add_body_p("Cơ chế giải mã sự kiện trong hàm handle(ev) sử dụng cấu trúc switch-case để cập nhật tức thời các cấu trúc bảng băm products, orders và sellers. Đặc biệt, để phục vụ việc hiển thị dòng thời gian trực quan cho người dùng, Indexer tự động truy vấn nhãn thời gian của từng khối block.timestamp và lưu trữ mảng timelines theo từng mã đơn hàng id, giúp người dùng có thể tra cứu chính xác từng bước xử lý kèm theo mã băm giao dịch (transactionHash) và số thứ tự khối.")

# Chèn Hình 4.2
add_image_block("fig_4_indexer_flow_bw.png", "Hình 4.2: Sơ đồ luồng xử lý đồng bộ sự kiện và chi trả Off-ramp tự động trong Backend", width_inches=6.2)

add_nav_heading("4.3.2. Cài đặt module chi trả Off-ramp tự động (MockOfframpProvider)", level=3)
add_body_p("Module Off-ramp được hiện thực hóa trong tệp backend/src/settlement.js. Khi một đơn hàng hoàn tất, sự kiện OrderCompleted được phát ra, Indexer không vội vã chi trả ngay mà đưa đơn hàng vào danh sách hàng đợi pendingPayouts để chờ đợi đủ số khối xác nhận an toàn (confirmations) nhằm phòng ngừa rủi ro phân nhánh chuỗi khối (Reorganization risk).")

add_body_p("Khi số khối xác nhận đã đạt yêu cầu (latestBlock - paidBlock + 1 >= confirmations), phương thức processPayouts() sẽ tự động kích hoạt hàm requestPayout(). Tại đây, hệ thống gọi hàm tokenToFiat() của hợp đồng PriceConverter để quy đổi lượng Stablecoin thực nhận sang đúng số tiền nội tệ của người bán, khấu trừ 0.5% phí dịch vụ chuyển đổi ngoại chuỗi, sinh mã chi trả PayoutId và tạo mã tham chiếu ngân hàng bankRef. Dữ liệu này được lập tức đẩy vào dòng thời gian của đơn hàng để cả người bán và người mua cùng theo dõi minh bạch.")

# Bảng 4.4
headers_4_4 = ["Tên sự kiện Blockchain", "Dữ liệu mang theo (Args)", "Hành động xử lý của Backend Indexer"]
widths_4_4 = [Inches(1.8), Inches(2.2), Inches(3.1)]
rows_4_4 = [
    ["SellerRegistered", "seller, name, country, payoutCurrency", "Đọc lại thông tin người bán; lưu vào bộ nhớ đệm sellers Map."],
    ["ProductListed", "productId, seller, price, currency, stock", "Truy vấn getProduct(); nạp sản phẩm mới vào danh mục sản phẩm."],
    ["OrderPaid", "orderId, productId, buyer, seller, tokenAmt", "Cập nhật trạng thái đơn thành Paid; trừ số lượng tồn kho sản phẩm."],
    ["OrderShipped", "orderId, tracking", "Cập nhật trạng thái đơn thành Shipped; ghi nhận mã vận đơn."],
    ["OrderCompleted", "orderId, seller, sellerAmount, fee", "Chuyển đơn sang Completed; đưa vào hàng đợi chi trả Off-ramp ngân hàng."],
    ["OrderRefunded", "orderId, buyer, amount", "Chuyển đơn sang Refunded; tự động hoàn lại số lượng tồn kho sản phẩm."],
    ["DisputeOpened", "orderId, buyer, reason", "Chuyển đơn sang Disputed; ghi nhận lý do khiếu nại vào dòng thời gian."],
    ["DisputeResolved", "orderId, buyerRefund, sellerAmount, fee", "Chuyển đơn sang Resolved; kích hoạt Off-ramp cho phần tiền của người bán."]
]
t4 = doc.add_table(rows=1, cols=3)
format_bw_table(t4, widths_4_4, headers_4_4, rows_4_4)
add_caption("Bảng 4.4: Bảng ánh xạ xử lý sự kiện chuỗi khối trong dịch vụ Backend Indexer")

# ==================== 4.4: GIAO DIỆN THỰC TẾ ====================
add_nav_heading("4.4. HIỆN THỰC HÓA GIAO DIỆN NGƯỜI DÙNG THỰC TẾ (FRONTEND DAPP)", level=2)

add_nav_heading("4.4.1. Tầng ngữ cảnh kết nối ví và hợp đồng (AppContext.jsx)", level=3)
add_body_p("Tầng giao diện người dùng được tổ chức tập trung quanh lớp ngữ cảnh AppContext.jsx sử dụng React Context API. Lớp ngữ cảnh này đảm nhận việc tự động kết nối và khởi tạo các đối tượng hợp đồng Ethers.js (Marketplace, PriceConverter, Token, Feeds) tương ứng với địa chỉ mạng đang chạy. Đặc biệt, để phục vụ việc kiểm thử và đánh giá thuận tiện nhất mà không bắt buộc người dùng phải cài đặt ví mở rộng MetaMask, AppContext tích hợp sẵn mảng tài khoản DEMO_ACCOUNTS.")

add_body_p("Khi người dùng chọn một vai trò mẫu trên thanh điều hướng, hàm connectDemo() sử dụng chuỗi khóa ghi nhớ (Mnemonic) mặc định của Hardhat kết hợp lớp quản lý NonceManager để tự động khởi tạo đối tượng ví HDNodeWallet cục bộ. Mọi thao tác ký giao dịch từ phê duyệt token (approve) đến thanh toán hay phân xử đều được ký và gửi trực tiếp qua nút mạng RPC mà người dùng không cần phải phê duyệt thủ công từng cửa sổ bật lên, mang lại sự mượt mà tối đa khi thuyết trình đồ án.")

add_nav_heading("4.4.2. Giao diện Cửa hàng và Hộp thoại báo giá tức thời (Shop.jsx)", level=3)
add_body_p("Giao diện Cửa hàng (Shop.jsx) là điểm tiếp cận chính của người mua, hiển thị danh mục sản phẩm thương mại điện tử đa quốc gia được phân nhóm theo quốc gia xuất xứ (Việt Nam, Nhật Bản, Pháp) và hình thức thanh toán (hàng vật lý hoặc hàng số tức thời). Trên thanh tiêu đề, người dùng có thể lựa chọn nhanh vai trò người mua, nhận tiền thử nghiệm miễn phí từ vòi Faucet mUSDC và theo dõi số dư ví thời gian thực.")

add_body_p("Khi người mua bấm Mua ngay, thành phần CheckoutModal tự động kích hoạt hàm fetchQuote() kết nối với Smart Contract PriceConverter và Chainlink Oracle để tính toán trực tiếp số lượng token mUSDC cần thanh toán theo tỷ giá hối đoái mới nhất. Hộp thoại hiển thị chi tiết số tiền nội tệ của người bán, tỷ giá tham chiếu, số phí sàn 1% khấu trừ và số USDC thực tế, mang lại trải nghiệm mua sắm minh bạch tuyệt đối.")

# Chèn Hình 4.3 (Ảnh chụp thực tế Shop)
add_image_block("fig_4_ui_shop.png", "Hình 4.3: Giao diện thực tế Cửa hàng GlobalMart và danh mục sản phẩm đa quốc gia", width_inches=6.2)

add_nav_heading("4.4.3. Giao diện Quản lý đơn hàng và Dòng thời gian On-chain (Orders.jsx)", level=3)
add_body_p("Giao diện Đơn mua (Orders.jsx) cung cấp công cụ theo dõi vòng đời đơn hàng theo thời gian thực. Mỗi đơn hàng được hiển thị dưới dạng thẻ thông tin trực quan, bao gồm tên sản phẩm, mã định danh đơn hàng, số tiền Stablecoin đã thanh toán và trạng thái hiện tại (Paid, Shipped, Completed, Disputed, Refunded).")

add_body_p("Đặc biệt, giao diện tích hợp sơ đồ dòng thời gian On-chain Timeline do dịch vụ Backend Indexer đồng bộ trực tiếp từ các sự kiện của chuỗi khối. Mỗi mốc sự kiện ghi rõ thời gian khối, mã băm giao dịch (transactionHash) và mã tham chiếu chuyển khoản ngân hàng Off-ramp khi hoàn thành. Người dùng có thể trực tiếp thực hiện các hành động tương tác như Xác nhận nhận hàng, Yêu cầu hoàn tiền hoặc Mở khiếu nại tranh chấp ngay trên từng thẻ đơn hàng.")

# Chèn Hình 4.4 (Ảnh chụp thực tế Orders)
add_image_block("fig_4_ui_orders.png", "Hình 4.4: Giao diện thực tế Quản lý đơn hàng và dòng thời gian thanh toán ký quỹ", width_inches=6.2)

add_nav_heading("4.4.4. Giao diện Kênh người bán và Giám sát tỷ giá Oracle (Seller.jsx & Oracle.jsx)", level=3)
add_body_p("Giao diện Kênh người bán (Seller.jsx) cho phép các thương nhân quốc tế đăng ký thông tin doanh nghiệp, lựa chọn đồng tiền định danh thụ hưởng (VNĐ, JPY, EUR) và niêm yết sản phẩm mới lên sàn phi tập trung. Khu vực Lịch sử quyết toán Off-ramp hiển thị chi tiết từng khoản thanh toán đã được ngân hàng đối tác chi trả về tài khoản nội tệ sau khi khấu trừ 0.5% phí xử lý chuyển đổi.")

# Chèn Hình 4.5 (Ảnh chụp thực tế Seller)
add_image_block("fig_4_ui_seller.png", "Hình 4.5: Giao diện thực tế Kênh người bán và lịch sử quyết toán ngoại tệ Off-ramp", width_inches=6.2)

add_body_p("Giao diện Giám sát tỷ giá Oracle (Oracle.jsx) là công cụ chuyên sâu phục vụ công tác kiểm chứng thuật toán và demo đồ án. Tại đây, hệ thống hiển thị trực quan các cặp tỷ giá tiền tệ đang hoạt động (VND/USD, JPY/USD, EUR/USD, USDC/USD) kèm theo thời gian cập nhật của từng vòng dữ liệu Chainlink Round. Người kiểm thử có thể chủ động kích hoạt tính năng Cập nhật tỷ giá giả lập hoặc mô phỏng tình huống đồng Stablecoin bị mất giá neo (Depeg) để quan sát cơ chế tự động bù giá của hệ thống.")

# Chèn Hình 4.6 (Ảnh chụp thực tế Oracle)
add_image_block("fig_4_ui_oracle.png", "Hình 4.6: Giao diện thực tế Bảng điều khiển giám sát Oracle và mô phỏng tỷ giá", width_inches=6.2)

# ==================== 4.5 ====================
add_nav_heading("4.5. KẾT LUẬN CHƯƠNG 4", level=2)
add_body_p("Chương 4 đã mô tả chi tiết toàn bộ quá trình cài đặt và hiện thực hóa hệ thống thanh toán xuyên biên giới với Stablecoin GlobalMart. Từ việc thiết lập môi trường phát triển Hardhat chuẩn mực, biên dịch tối ưu hóa viaIR, cài đặt các thuật toán quy đổi tỷ giá an toàn trong PriceConverter.sol, xây dựng logic ký quỹ Escrow và thanh toán tức thời trong Marketplace.sol, cho đến việc phát triển dịch vụ Indexer lắng nghe sự kiện đồng bộ và ứng dụng giao diện React DApp thân thiện. Toàn bộ mã nguồn và giao diện người dùng đã được triển khai chạy thử nghiệm thực tế thành công, sẵn sàng cho công tác kiểm thử, đo lường chi phí gas và đánh giá chất lượng trong chương tiếp theo.")

try:
    doc.save(DOC_PATH)
    print("BaoCao_Chuong4_CaiDatHeThong.docx generated successfully at:", DOC_PATH)
except PermissionError:
    fallback_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "BaoCao_Chuong4_CaiDatHeThong_HoanChinh.docx")
    doc.save(fallback_path)
    print("Tập tin gốc đang mở trong Word. Đã lưu tại fallback:", fallback_path)
