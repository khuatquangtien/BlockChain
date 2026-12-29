import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

DOC_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "BaoCao_Phan3_PhanTichYeuCau.docx")
IMG_DIR = os.path.join(os.path.dirname(__file__), "diagram_output")

doc = docx.Document()

# ----------------- PAGE MARGINS -----------------
for section in doc.sections:
    section.top_margin = Inches(0.98)     # ~2.5 cm
    section.bottom_margin = Inches(0.98)  # ~2.5 cm
    section.left_margin = Inches(1.18)    # ~3.0 cm
    section.right_margin = Inches(0.79)   # ~2.0 cm

# ----------------- STYLES -----------------
COLOR_PRIMARY = RGBColor(30, 58, 138)    # Deep Blue #1E3A8A
COLOR_SECONDARY = RGBColor(37, 99, 235)  # Royal Blue #2563EB
COLOR_TEXT = RGBColor(15, 23, 42)        # Slate #0F172A

# Base Normal Style
normal_style = doc.styles['Normal']
normal_style.font.name = 'Times New Roman'
normal_style.font.size = Pt(13)
normal_style.font.color.rgb = COLOR_TEXT
normal_style.paragraph_format.line_spacing = 1.3
normal_style.paragraph_format.space_after = Pt(6)

def set_cell_background(cell, hex_color):
    shading_elm = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading_elm)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('w:top', top), ('w:bottom', bottom), ('w:left', left), ('w:right', right)]:
        node = parse_xml(f'<{m} {nsdecls("w")} w:w="{val}" w:type="dxa"/>')
        tcMar.append(node)
    tcPr.append(tcMar)

def add_heading_1(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(16)
    run.font.bold = True
    run.font.color.rgb = COLOR_PRIMARY
    return p

def add_heading_2(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(14)
    run.font.bold = True
    run.font.color.rgb = COLOR_SECONDARY
    return p

def add_heading_3(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(13)
    run.font.bold = True
    run.font.italic = True
    run.font.color.rgb = COLOR_TEXT
    return p

def add_p(text, bold_prefix="", italic=False):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.3
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Inches(0)
    p.paragraph_format.first_line_indent = Inches(0.5)  # Thụt lề 1.27 cm chuẩn thước đo Word
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.font.name = 'Times New Roman'
        r_pre.font.size = Pt(13)
        r_pre.font.bold = True
    r = p.add_run(text)
    r.font.name = 'Times New Roman'
    r.font.size = Pt(13)
    r.font.italic = italic
    return p

def add_caption(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    r.font.name = 'Times New Roman'
    r.font.size = Pt(11)
    r.font.bold = True
    r.font.italic = True
    r.font.color.rgb = RGBColor(71, 85, 105)
    return p

def format_table(table, col_widths, headers, rows):
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    # Header Row
    hdr_cells = table.rows[0].cells
    for i, title in enumerate(headers):
        hdr_cells[i].text = title
        set_cell_background(hdr_cells[i], "1E3A8A") # Navy Blue
        set_cell_margins(hdr_cells[i], top=120, bottom=120, left=150, right=150)
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for r in p.runs:
            r.font.name = 'Times New Roman'
            r.font.size = Pt(11.5)
            r.font.bold = True
            r.font.color.rgb = RGBColor(255, 255, 255)

    # Data Rows
    for r_idx, row_data in enumerate(rows):
        row_cells = table.add_row().cells
        bg_color = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_data):
            row_cells[c_idx].text = str(val)
            set_cell_background(row_cells[c_idx], bg_color)
            set_cell_margins(row_cells[c_idx], top=100, bottom=100, left=140, right=140)
            p = row_cells[c_idx].paragraphs[0]
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_after = Pt(2)
            # Alignment: column 0 or code centered
            if c_idx == 0 or len(str(val)) < 12:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            for r in p.runs:
                r.font.name = 'Times New Roman'
                r.font.size = Pt(11)

    # Set Column Widths
    for row in table.rows:
        for idx, width in enumerate(col_widths):
            row.cells[idx].width = width

print("Building Title...")
# Header Title
p_title = doc.add_paragraph()
p_title.paragraph_format.space_before = Pt(0)
p_title.paragraph_format.space_after = Pt(14)
p_title.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
r1 = p_title.add_run("BÁO CÁO CHUYÊN ĐỀ TỐT NGHIỆP / ĐỒ ÁN BLOCKCHAIN\n")
r1.font.size = Pt(14)
r1.font.bold = True
r1.font.color.rgb = RGBColor(71, 85, 105)
r2 = p_title.add_run("ĐỀ TÀI: XÂY DỰNG HỆ THỐNG THANH TOÁN XUYÊN BIÊN GIỚI VỚI STABLECOIN\n\n")
r2.font.size = Pt(16)
r2.font.bold = True
r2.font.color.rgb = COLOR_PRIMARY
r3 = p_title.add_run("PHẦN 3: PHÂN TÍCH YÊU CẦU HỆ THỐNG")
r3.font.size = Pt(18)
r3.font.bold = True
r3.font.color.rgb = COLOR_PRIMARY

# ----------------- SECTION 3.1 -----------------
add_heading_1("3.1. KHẢO SÁT BÀI TOÁN NGHIỆP VỤ THANH TOÁN XUYÊN BIÊN GIỚI")

add_p("Trong bối cảnh thương mại quốc tế, các doanh nghiệp và thương nhân bán lẻ tại Việt Nam ngày càng có nhu cầu xuất khẩu hàng hóa và dịch vụ số ra thị trường toàn cầu. Tuy nhiên, quy trình thanh toán truyền thống qua mạng lưới ngân hàng đại lý (SWIFT) hoặc các cổng thẻ tín dụng quốc tế (Visa, MasterCard) bộc lộ nhiều điểm nghẽn nghiêm trọng về chi phí, tốc độ và độ an toàn. Người bán tại Việt Nam có nhu cầu nhận thanh toán bằng đồng tiền nội tệ (VNĐ) để trang trải chi phí sản xuất và hạch toán thuế, trong khi khách hàng quốc tế lại sở hữu các đồng ngoại tệ khác nhau (USD, EUR, JPY) và mong muốn thanh toán trực tiếp bằng các tài sản kỹ thuật số có giá trị ổn định như Stablecoin (USDC).")

add_p("Để làm rõ cơ sở lựa chọn công nghệ, hệ thống tiến hành so sánh toàn diện giữa mô hình thanh toán truyền thống và mô hình cổng thanh toán dựa trên hợp đồng thông minh kết hợp mạng lưới Oracle phi tập trung:")

# Table 3.1
headers_3_1 = ["Tiêu chí so sánh", "Hạ tầng truyền thống (SWIFT / Thẻ quốc tế)", "Hệ thống GlobalMart (Stablecoin + Chainlink)"]
widths_3_1 = [Inches(1.8), Inches(2.6), Inches(2.6)]
rows_3_1 = [
    ["Thời gian xử lý & thanh quyết toán", "Từ 2 đến 5 ngày làm việc (nghỉ lễ, cuối tuần)", "Tức thời (tính bằng giây, hoàn tất trong 1 block)"],
    ["Chi phí giao dịch trung gian", "Chiếm 3% - 8% tổng giá trị (nhiều ngân hàng đại lý)", "Chi phí cực thấp (chỉ tốn phí gas mạng chuỗi khối + 1.5% phí sàn)"],
    ["Cơ chế quy đổi tỷ giá ngoại hối", "Chênh lệch giá mua - bán (Spread) lớn, phí đổi ngoại tệ ẩn", "Đọc trực tiếp từ Chainlink Price Feeds khách quan, minh bạch"],
    ["Độ an toàn & Tranh chấp", "Dễ bị bồi hoàn gian lận thẻ tín dụng (Chargeback Fraud)", "Bất biến on-chain; có cơ chế ký quỹ Escrow bảo vệ cả 2 phía"],
    ["Rào cản gia nhập & Thủ tục", "Yêu cầu đăng ký phức tạp, thủ tục mở tài khoản ngoại tệ ngặt nghèo", "Chỉ cần địa chỉ ví cá nhân (MetaMask/Web3), hoạt động 24/7 toàn cầu"]
]
t1 = doc.add_table(rows=1, cols=3)
format_table(t1, widths_3_1, headers_3_1, rows_3_1)
add_caption("Bảng 3.1: So sánh giải pháp thanh toán truyền thống và giải pháp Blockchain / Stablecoin")

add_p("Từ kết quả khảo sát trên, bài toán nghiệp vụ đặt ra yêu cầu phải xây dựng một hệ thống giải quyết đồng thời ba mắt xích: (1) Cho phép người bán niêm yết giá theo nội tệ; (2) Tự động chuyển đổi tỷ giá sang Stablecoin bằng Oracle phi tập trung để khách hàng quốc tế thanh toán tức thời hoặc qua ký quỹ; và (3) Tự động kích hoạt quy trình Off-ramp chuyển tiền về tài khoản ngân hàng của doanh nghiệp khi giao dịch hoàn tất.")

# ----------------- SECTION 3.2 -----------------
add_heading_1("3.2. YÊU CẦU CỦA HỆ THỐNG")

add_heading_2("3.2.1. Yêu cầu chức năng (Functional Requirements - FR)")
add_p("Hệ thống cổng thanh toán và sàn thương mại điện tử xuyên biên giới được phân rã thành 12 nhóm yêu cầu chức năng chính, bao quát toàn bộ quy trình từ khâu niêm yết, báo giá, thanh toán, quản lý ký quỹ đến phân xử tranh chấp và quyết toán ngân hàng:")

# Table 3.2
headers_3_2 = ["Mã YC", "Tên yêu cầu chức năng", "Mô tả chi tiết chức năng", "Thực thi", "Ưu tiên"]
widths_3_2 = [Inches(0.9), Inches(1.8), Inches(2.7), Inches(0.9), Inches(0.7)]
rows_3_2 = [
    ["FR-01", "Đăng ký hồ sơ người bán", "Người bán khai báo tên cửa hàng, quốc gia và tiền tệ thụ hưởng (VND/EUR/JPY/USD) để nhận chi trả.", "On-chain", "Must"],
    ["FR-02", "Niêm yết sản phẩm đa tiền tệ", "Người bán đăng tải sản phẩm, giá bán theo nội tệ, số lượng tồn kho và phân loại hàng số hay hàng vật lý.", "On-chain", "Must"],
    ["FR-03", "Cập nhật sản phẩm & kho", "Người bán điều chỉnh giá bán, tồn kho hoặc chuyển đổi trạng thái hiển thị mở bán / ẩn sản phẩm.", "On-chain", "Should"],
    ["FR-04", "Báo giá tỷ giá Oracle thời gian thực", "Truy vấn hợp đồng PriceConverter để quy đổi giá niêm yết sang số lượng USDC chính xác qua Chainlink.", "On-chain", "Must"],
    ["FR-05", "Thanh toán tức thời (Instant Checkout)", "Khách hàng approve và thanh toán USDC cho sản phẩm số; tiền chuyển thẳng tới người bán trừ phí sàn.", "On-chain", "Must"],
    ["FR-06", "Thanh toán ký quỹ (Escrow Checkout)", "Thanh toán sản phẩm vật lý; tiền USDC được khóa an toàn trong hợp đồng và trừ số lượng tồn kho.", "On-chain", "Must"],
    ["FR-07", "Phòng chống trượt giá (Slippage)", "Cho phép thiết lập maxTokenAmount; giao dịch tự động hủy nếu tỷ giá biến động vượt ngưỡng cho phép.", "On-chain", "Must"],
    ["FR-08", "Cập nhật mã vận đơn giao hàng", "Người bán cập nhật mã theo dõi vận chuyển (Tracking number) chuyển đơn hàng sang trạng thái Shipped.", "On-chain", "Must"],
    ["FR-09", "Xác nhận nhận hàng & Giải ngân", "Khách hàng bấm xác nhận đã nhận hàng; hợp đồng tự động giải ngân USDC cho người bán và trích phí sàn.", "On-chain", "Must"],
    ["FR-10", "Xử lý thời hạn tự động (Timeouts)", "Khách hủy đơn hoàn tiền nếu quá 7 ngày chưa giao; người bán tự thu tiền nếu quá 14 ngày khách không xác nhận.", "On-chain", "Must"],
    ["FR-11", "Khiếu nại & Phân xử (Dispute)", "Khách mở khiếu nại nếu hàng lỗi/hỏng; Quản trị viên phân xử hoàn trả tỷ lệ % USDC cho hai bên on-chain.", "On-chain", "Should"],
    ["FR-12", "Chi trả Off-ramp về ngân hàng", "Backend lắng nghe sự kiện OrderCompleted, quy đổi USDC sang tiền tệ thụ hưởng và tạo lệnh chi trả ngân hàng.", "Off-chain", "Must"]
]
t2 = doc.add_table(rows=1, cols=5)
format_table(t2, widths_3_2, headers_3_2, rows_3_2)
add_caption("Bảng 3.2: Danh mục yêu cầu chức năng hệ thống (Functional Requirements)")

add_heading_2("3.2.2. Yêu cầu phi chức năng (Non-Functional Requirements - NFR)")
add_p("Do đặc thù trực tiếp xử lý tài sản tài chính trên môi trường mạng phi tập trung, các yêu cầu phi chức năng đóng vai trò quyết định đến tính an toàn và khả năng vận hành của hệ thống:")

# Table 3.3
headers_3_3 = ["Mã YC", "Nhóm yêu cầu", "Tiêu chuẩn kỹ thuật và tiêu chí định lượng đạt được"]
widths_3_3 = [Inches(0.9), Inches(1.8), Inches(4.3)]
rows_3_3 = [
    ["NFR-01", "Bảo mật Smart Contract", "Áp dụng OpenZeppelin ReentrancyGuard chống tấn công tái nhập; SafeERC20 đảm bảo an toàn chuyển tiền token; kiểm soát quyền Ownable chặt chẽ."],
    ["NFR-02", "An toàn dữ liệu Oracle", "Loại bỏ hoàn toàn rủi ro dữ liệu tỷ giá quá hạn (Stale Price) thông qua kiểm tra maxStaleness; phòng chống trường hợp Stablecoin bị lệch giá (Depeg)."],
    ["NFR-03", "Tối ưu hóa phí Gas", "Biên dịch Solidity với cờ viaIR và bộ tối ưu hóa optimizer 200 runs; cấu trúc struct đóng gói bộ nhớ chặt chẽ (pack storage variables) để giảm chi phí gas."],
    ["NFR-04", "Tính toàn vẹn dữ liệu", "Smart contract là nguồn sự thật duy nhất (Single Source of Truth); dịch vụ Backend Indexer có khả năng tự động khôi phục dữ liệu từ block 0 khi khởi động lại."],
    ["NFR-05", "Tính sẵn sàng & Khẩn cấp", "Tích hợp mẫu thiết kế Pausable cho phép Quản trị viên kích hoạt tạm dừng toàn bộ giao dịch mua bán trên sàn ngay lập tức khi phát hiện sự cố."],
    ["NFR-06", "Trải nghiệm người dùng (UX)", "Giao diện React + Ethers.js v6 phản hồi mượt mà; tích hợp sẵn 7 tài khoản demo theo vai trò giúp kiểm thử đầy đủ nghiệp vụ mà không cần cài đặt ví phức tạp."]
]
t3 = doc.add_table(rows=1, cols=3)
format_table(t3, widths_3_3, headers_3_3, rows_3_3)
add_caption("Bảng 3.3: Danh mục yêu cầu phi chức năng hệ thống (Non-Functional Requirements)")

# ----------------- SECTION 3.3 -----------------
add_heading_1("3.3. XÁC ĐỊNH TÁC NHÂN VÀ MA TRẬN PHÂN QUYỀN")

add_p("Hệ thống xác định 4 nhóm tác nhân chính tham gia tương tác vào quy trình nghiệp vụ:")
add_p("1. Khách hàng (Buyer): Là cá nhân hoặc tổ chức quốc tế sở hữu ví Web3, thực hiện xem sản phẩm, nhận báo giá quy đổi tỷ giá, thanh toán bằng Stablecoin, xác nhận nhận hàng hoặc mở khiếu nại khi có sự cố.")
add_p("2. Người bán / Doanh nghiệp (Seller / Merchant): Là các đơn vị kinh doanh đăng ký cửa hàng, niêm yết sản phẩm theo đồng nội tệ, cập nhật thông tin giao hàng, chủ động hoàn tiền cho khách và nhận chi trả doanh thu qua Off-ramp.")
add_p("3. Quản trị viên sàn (Admin): Là chủ sở hữu (Owner) của hợp đồng thông minh, có thẩm quyền điều chỉnh tỷ lệ phí sàn, cập nhật thời hạn giao hàng/xác nhận, kích hoạt tạm dừng sàn khẩn cấp và phân xử các khiếu nại tranh chấp.")
add_p("4. Hệ thống bên ngoài (External Systems): Bao gồm Mạng lưới Chainlink Price Feeds (cung cấp nguồn cấp dữ liệu tỷ giá ngoại tệ khách quan) và Đối tác Off-ramp (thực hiện thanh toán tiền pháp định về tài khoản ngân hàng).")

add_p("Bảng ma trận phân quyền dưới đây thể hiện chi tiết quyền hạn tương tác của từng tác nhân đối với các chức năng chính:")

# Table 3.4
headers_3_4 = ["Chức năng nghiệp vụ", "Khách hàng (Buyer)", "Người bán (Seller)", "Quản trị viên (Admin)", "Chainlink / Off-ramp"]
widths_3_4 = [Inches(2.5), Inches(1.1), Inches(1.1), Inches(1.1), Inches(1.2)]
rows_3_4 = [
    ["Đăng ký & Cập nhật cửa hàng", "Không", "Toàn quyền", "Khóa / Mở khóa", "Không"],
    ["Niêm yết & Sửa đổi sản phẩm", "Chỉ xem", "Toàn quyền (sản phẩm của mình)", "Ẩn sản phẩm", "Không"],
    ["Tra cứu tỷ giá & Báo giá quy đổi", "Xem", "Xem", "Xem & cấu hình feed", "Cung cấp tỷ giá"],
    ["Thanh toán tức thời / Ký quỹ", "Thực hiện", "Không", "Không", "Không"],
    ["Cập nhật vận đơn (Shipping)", "Xem", "Thực hiện", "Xem", "Không"],
    ["Xác nhận nhận hàng (Release)", "Thực hiện", "Không", "Không", "Không"],
    ["Tự thu tiền quá hạn (Claim)", "Không", "Thực hiện (sau 14 ngày)", "Không", "Không"],
    ["Hủy đơn quá hạn (Cancel)", "Thực hiện (sau 7 ngày)", "Không", "Không", "Không"],
    ["Chủ động hoàn tiền (Refund)", "Không", "Thực hiện", "Không", "Không"],
    ["Mở khiếu nại (Open Dispute)", "Thực hiện", "Không", "Không", "Không"],
    ["Phân xử khiếu nại (Resolve)", "Xem kết quả", "Xem kết quả", "Toàn quyền quyết định", "Không"],
    ["Cấu hình phí & Tạm dừng sàn", "Không", "Không", "Toàn quyền", "Không"],
    ["Quyết toán Off-ramp ngân hàng", "Không", "Nhận tiền", "Giám sát", "Thực thi chi trả"]
]
t4 = doc.add_table(rows=1, cols=5)
format_table(t4, widths_3_4, headers_3_4, rows_3_4)
add_caption("Bảng 3.4: Ma trận phân quyền tác nhân trong hệ thống (Actor-Permission Matrix)")

# ----------------- SECTION 3.4 -----------------
add_heading_1("3.4. BIỂU ĐỒ USE CASE VÀ PHÂN RÃ CHỨC NĂNG")

add_p("Nhằm trực quan hóa cấu trúc chức năng và mối quan hệ tương tác giữa các tác nhân với hệ thống, đồ án xây dựng Sơ đồ phân rã chức năng (Hình 3.1) và Biểu đồ Use Case tổng quan (Hình 3.2):")

# Insert Functional Decomposition Image
img_decomp = os.path.join(IMG_DIR, "fig_3_1_functional_decomposition.png")
if os.path.exists(img_decomp):
    p_img1 = doc.add_paragraph()
    p_img1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img1.add_run().add_picture(img_decomp, width=Inches(6.2))
    add_caption("Hình 3.1: Sơ đồ phân rã chức năng hệ thống (Functional Decomposition Tree)")

add_p("Toàn bộ chức năng của hệ thống được tổ chức thành 4 phân hệ chính: (1) Quản lý người bán và sản phẩm; (2) Dịch vụ Oracle tỷ giá và quy đổi; (3) Cổng thanh toán và giải pháp ký quỹ Escrow; và (4) Xử lý tranh chấp, quyết toán Off-ramp và quản trị hệ thống. Mỗi phân hệ bao gồm các chức năng con độc lập nhưng phối hợp chặt chẽ với nhau thông qua cơ chế phát sự kiện trên chuỗi khối.")

# Insert Use Case Image
img_uc = os.path.join(IMG_DIR, "fig_3_2_usecase_tong_the.png")
if os.path.exists(img_uc):
    p_img2 = doc.add_paragraph()
    p_img2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img2.add_run().add_picture(img_uc, width=Inches(6.5))
    add_caption("Hình 3.2: Biểu đồ Use Case tổng thể hệ thống (System Use Case Diagram)")

add_p("Biểu đồ Use Case tổng thể phản ánh ranh giới rõ ràng giữa ứng dụng phân tán với các tác nhân người dùng và hệ thống ngoại vi. Khách hàng và Người bán tương tác trực tiếp với các hàm nghiệp vụ thông qua việc ký giao dịch ví Web3, trong khi Quản trị viên đóng vai trò phân xử và quản trị tham số. Mạng lưới Chainlink Oracle và Nhà cung cấp Off-ramp đóng vai trò là các hệ thống hỗ trợ tự động bên ngoài đảm bảo tính chính xác của tỷ giá và tính khả thi của dòng tiền pháp định.")

# ----------------- SECTION 3.5 -----------------
add_heading_1("3.5. BẢNG ĐẶC TẢ CHI TIẾT CÁC USE CASE CỐT LÕI")

add_p("Dưới đây là bảng đặc tả chi tiết 8 Use Case cốt lõi nhất của hệ thống, tuân thủ theo tiêu chuẩn đặc tả phần mềm chuyên nghiệp (bao gồm Tác nhân, Tiền điều kiện, Hậu điều kiện, Luồng sự kiện chính và Luồng ngoại lệ):")

def add_usecase_spec(uc_id, uc_name, actor, pre, post, main_flow, alt_flow):
    add_heading_2(f"{uc_id}: {uc_name}")
    table = doc.add_table(rows=1, cols=2)
    widths = [Inches(1.8), Inches(5.2)]
    headers = ["Thành phần đặc tả", "Nội dung chi tiết"]
    rows = [
        ["Mã & Tên Use Case", f"{uc_id}: {uc_name}"],
        ["Tác nhân (Actor)", actor],
        ["Mục đích", f"Mô tả quy trình thực hiện chức năng {uc_name}."],
        ["Tiền điều kiện", pre],
        ["Hậu điều kiện", post],
        ["Luồng sự kiện chính (Main Flow)", main_flow],
        ["Luồng ngoại lệ / Rẽ nhánh (Exceptions)", alt_flow]
    ]
    format_table(table, widths, headers, rows)
    add_caption(f"Bảng đặc tả {uc_id}: {uc_name}")

# UC-01
add_usecase_spec(
    "UC-01", "Đăng ký và cập nhật hồ sơ người bán (Register / Update Seller)",
    "Người bán (Seller)",
    "Người bán đã kết nối ví Web3 thành công vào hệ thống.",
    "Hồ sơ người bán được lưu trữ trên Smart Contract và phát ra sự kiện SellerRegistered.",
    "1. Người bán chọn tab 'Kênh người bán' trên giao diện.\n"
    "2. Hệ thống hiển thị biểu mẫu yêu cầu nhập: Tên cửa hàng, Quốc gia và chọn Tiền tệ thụ hưởng (VND, JPY, EUR, USD).\n"
    "3. Người bán điền thông tin và bấm 'Đăng ký on-chain'.\n"
    "4. Ví Web3 yêu cầu người dùng xác nhận ký giao dịch gọi hàm registerSeller().\n"
    "5. Giao dịch được thợ đào đóng gói vào khối; Backend bắt sự kiện cập nhật danh bạ cửa hàng.",
    "4a. Người bán từ chối ký trên ví: Giao dịch bị hủy, hiển thị thông báo lỗi.\n"
    "4b. Tên cửa hàng để trống hoặc tiền tệ thụ hưởng không được hỗ trợ bởi Oracle: Smart contract trả lỗi revert và hoàn trả giao dịch."
)

# UC-02
add_usecase_spec(
    "UC-02", "Niêm yết sản phẩm mới (List Product)",
    "Người bán (Seller)",
    "Người bán đã đăng ký cửa hàng thành công và đang ở trạng thái hoạt động (active = true).",
    "Sản phẩm mới được lưu vào hợp đồng Marketplace với ID tự tăng; phát sự kiện ProductListed.",
    "1. Người bán vào tab Kênh người bán, cuộn đến phần 'Đăng sản phẩm mới'.\n"
    "2. Nhập thông tin: Tên sản phẩm, Biểu tượng/Ảnh, Mô tả, Giá niêm yết theo nội tệ, Tiền tệ, Số lượng kho và tích chọn loại hàng (Tức thời hay Escrow).\n"
    "3. Người bán bấm 'Đăng sản phẩm on-chain'.\n"
    "4. Người bán xác nhận ký giao dịch gọi hàm listProduct() trên ví.\n"
    "5. Smart contract ghi nhận sản phẩm mới; Backend Indexer cập nhật danh mục hàng hóa trên sàn.",
    "4a. Người bán chưa đăng ký hoặc bị quản trị viên khóa: Hợp đồng từ chối thực thi (MP: NOT_ACTIVE_SELLER).\n"
    "4b. Giá bán nhỏ hơn hoặc bằng 0: Hợp đồng báo lỗi MP: INVALID_PRODUCT."
)

# UC-03
add_usecase_spec(
    "UC-03", "Báo giá và quy đổi tỷ giá qua Chainlink Oracle (Quote)",
    "Khách hàng (Buyer)",
    "Sản phẩm tồn tại trên hệ thống và còn tồn kho hợp lệ.",
    "Hệ thống trả về chính xác số lượng tiền pháp định, số lượng Stablecoin USDC cần trả và phí sàn.",
    "1. Khách hàng bấm 'Mua ngay bằng USDC' tại một sản phẩm bất kỳ.\n"
    "2. Khách hàng nhập số lượng muốn mua (quantity).\n"
    "3. Giao diện tự động gọi hàm quote(productId, quantity) trên hợp đồng Marketplace.\n"
    "4. Marketplace gọi tiếp sang hợp đồng PriceConverter để đọc tỷ giá mới nhất từ Chainlink Oracle (getUsdPrice).\n"
    "5. Hệ thống hiển thị bảng báo giá minh bạch: Tổng tiền nội tệ, Tỷ giá Oracle, Số USDC cần thanh toán và Mức trượt giá tối đa.",
    "4a. Dữ liệu tỷ giá Oracle bị quá hạn (vượt maxStaleness): Hợp đồng báo lỗi StalePrice; giao diện cảnh báo tạm ngưng thanh toán vì lý do an toàn.\n"
    "4b. Số lượng mua vượt quá số lượng tồn kho: Giao diện vô hiệu hóa nút thanh toán."
)

# UC-04
add_usecase_spec(
    "UC-04", "Thanh toán tức thời bằng Stablecoin (Instant Checkout)",
    "Khách hàng (Buyer)",
    "Sản phẩm là hàng số (instant = true), khách hàng có đủ số dư USDC trong ví.",
    "USDC được chuyển thẳng cho người bán (sau khi trừ phí sàn); đơn hàng chuyển trạng thái Completed tức thời.",
    "1. Sau khi nhận báo giá quy đổi tại modal thanh toán, khách hàng bấm 'Xác nhận thanh toán USDC'.\n"
    "2. Nếu chưa cấp quyền chi tiêu, hệ thống kích hoạt giao dịch approve() cho hợp đồng Marketplace.\n"
    "3. Hệ thống kích hoạt giao dịch checkout(productId, quantity, maxTokenAmount).\n"
    "4. Hợp đồng Marketplace trừ tồn kho, thu tiền USDC của khách, nhận thấy instant = true nên lập tức chuyển (tokenAmount - fee) cho người bán và fee cho ví sàn.\n"
    "5. Trạng thái đơn hàng chuyển thành Completed ngay trong khối đó; phát sự kiện OrderCompleted.",
    "3a. Tỷ giá thị trường biến động khiến số USDC vượt quá maxTokenAmount: Hợp đồng báo lỗi MP: SLIPPAGE và hủy giao dịch.\n"
    "3b. Khách hàng tự mua sản phẩm của chính mình: Hợp đồng báo lỗi MP: SELF_PURCHASE."
)

# UC-05
add_usecase_spec(
    "UC-05", "Thanh toán ký quỹ Escrow và Xác nhận nhận hàng (Escrow Flow)",
    "Khách hàng (Buyer) & Người bán (Seller)",
    "Sản phẩm là hàng vật lý (instant = false), khách hàng có đủ số dư USDC.",
    "Tiền USDC được giữ an toàn trong Smart Contract; khi khách xác nhận đã nhận hàng, tiền được giải ngân cho người bán.",
    "1. Khách hàng thực hiện checkout() cho đơn hàng vật lý.\n"
    "2. Hợp đồng chuyển USDC của khách vào lưu ký tại địa chỉ của Marketplace; đơn hàng chuyển trạng thái Paid (Escrow giữ tiền).\n"
    "3. Người bán chuẩn bị hàng, nhập mã vận đơn và gọi markShipped(orderId, tracking); đơn chuyển sang Shipped.\n"
    "4. Khách hàng nhận được hàng thực tế ngoài đời, kiểm tra chất lượng và bấm 'Đã nhận hàng (Giải ngân)' gọi confirmDelivery(orderId).\n"
    "5. Hợp đồng tự động giải ngân USDC cho người bán, trích phí sàn và chuyển đơn sang trạng thái Completed.",
    "3a. Người bán không phải chủ sở hữu đơn hàng thực hiện giao hàng: Hợp đồng từ chối MP: NOT_SELLER_OF_ORDER.\n"
    "4a. Người không phải người mua thực hiện xác nhận nhận hàng: Hợp đồng báo lỗi MP: NOT_BUYER."
)

# UC-06
add_usecase_spec(
    "UC-06", "Mở khiếu nại và Phân xử tranh chấp (Dispute Resolution)",
    "Khách hàng (Buyer) & Quản trị viên (Admin)",
    "Đơn hàng đang ở trạng thái Paid hoặc Shipped nhưng hàng hóa bị hư hỏng, thiếu sót hoặc sai mô tả.",
    "Đơn hàng chuyển sang trạng thái Disputed và được giải quyết phân chia tiền công bằng bằng resolveDispute().",
    "1. Khách hàng phát hiện hàng hóa bị lỗi, bấm nút 'Khiếu nại' tại đơn hàng trong tab Đơn mua.\n"
    "2. Nhập lý do khiếu nại và ký giao dịch gọi openDispute(orderId, reason); đơn chuyển trạng thái Disputed.\n"
    "3. Quản trị viên (Admin) kiểm tra thông tin và bằng chứng hai bên tại tab Quản trị.\n"
    "4. Quản trị viên sử dụng thanh trượt thiết lập tỷ lệ hoàn tiền cho khách (ví dụ 60% hoàn khách, 40% cho người bán).\n"
    "5. Quản trị viên ký giao dịch resolveDispute(orderId, refundBps); hợp đồng tự động chia tiền theo đúng tỷ lệ và chuyển đơn sang Resolved.",
    "2a. Đơn hàng đã ở trạng thái Completed: Hợp đồng từ chối tiếp nhận khiếu nại MP: BAD_STATUS.\n"
    "5a. Người không phải Admin cố tình gọi lệnh phân xử: Bị hợp đồng chặn bằng lỗi OwnableUnauthorizedAccount."
)

# UC-07
add_usecase_spec(
    "UC-07", "Xử lý thời hạn tự động: Hủy đơn quá hạn & Thu tiền quá hạn (Timeouts)",
    "Khách hàng (Buyer) & Người bán (Seller)",
    "Giao dịch đã vượt quá thời hạn quy định (shippingWindow = 7 ngày hoặc confirmWindow = 14 ngày).",
    "Tiền được hoàn trả tự động cho khách hoặc tự động giải ngân cho người bán mà không cần sự đồng ý của bên kia.",
    "1. Trường hợp 1: Người bán không chịu giao hàng sau 7 ngày kể từ khi đặt; Khách hàng gọi cancelOrder(orderId). Hợp đồng hoàn 100% USDC cho khách và cộng lại tồn kho.\n"
    "2. Trường hợp 2: Người bán đã giao hàng nhưng khách hàng không chịu xác nhận sau 14 ngày kể từ khi giao; Người bán gọi claimPayment(orderId). Hợp đồng tự động giải ngân tiền cho người bán.",
    "1a. Khách hàng gọi hủy đơn trước thời hạn 7 ngày: Hợp đồng từ chối bằng lỗi MP: TOO_EARLY.\n"
    "2a. Người bán gọi nhận tiền trước thời hạn 14 ngày: Hợp đồng từ chối bằng lỗi MP: TOO_EARLY."
)

# UC-08
add_usecase_spec(
    "UC-08", "Tự động chi trả Off-ramp về tài khoản ngân hàng (Off-ramp Settlement)",
    "Dịch vụ Backend & Đối tác Off-ramp",
    "Đơn hàng chuyển sang trạng thái Completed hoặc Resolved và khối chứa giao dịch đã nhận đủ số block xác nhận (confirmations).",
    "Hệ thống phát sinh lệnh chi trả Off-ramp (PayoutId), chuyển đổi doanh thu USDC ra đúng số tiền nội tệ và tạo mã tham chiếu ngân hàng.",
    "1. Dịch vụ Backend Indexer liên tục quét các khối mới trên chuỗi khối.\n"
    "2. Khi phát hiện sự kiện OrderCompleted hoặc DisputeResolved, hệ thống đưa đơn hàng vào hàng đợi chờ đủ số block xác nhận an toàn.\n"
    "3. Khi đạt đủ xác nhận, Indexer truy vấn hợp đồng PriceConverter.tokenToFiat() để tính toán chính xác giá trị quy đổi theo tiền tệ thụ hưởng của người bán.\n"
    "4. Hệ thống gọi module MockOfframpProvider.requestPayout() tính toán phí chuyển đổi (0.5%), tạo bản ghi thanh toán, gắn mã giao dịch ngân hàng (bankRef) và gửi thông báo Webhook.",
    "3a. Lỗi kết nối RPC hoặc hợp đồng PriceConverter gặp sự cố tỷ giá: Đơn hàng được giữ lại hàng đợi để tự động thử lại ở chu kỳ tiếp theo."
)

# ----------------- SECTION 3.6 -----------------
add_heading_1("3.6. BIỂU ĐỒ CHUYỂN TRẠNG THÁI ĐƠN HÀNG (STATE MACHINE DIAGRAM)")

add_p("Vòng đời của một đơn hàng trong hợp đồng thông minh Marketplace được quản lý nghiêm ngặt thông qua kiểu liệt kê enum OrderStatus bao gồm 7 trạng thái: None (chưa tạo), Paid (tiền đã vào Escrow), Shipped (người bán đã giao hàng), Completed (tiền đã giải ngân cho người bán), Refunded (tiền đã hoàn cho khách), Disputed (đang khiếu nại) và Resolved (quản trị viên đã phân xử xong).")

# Insert State Machine Image
img_state = os.path.join(IMG_DIR, "fig_3_6_order_state_machine.png")
if os.path.exists(img_state):
    p_img3 = doc.add_paragraph()
    p_img3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img3.add_run().add_picture(img_state, width=Inches(6.2))
    add_caption("Hình 3.3: Sơ đồ máy trạng thái đơn hàng (Order State Machine Diagram)")

add_p("Chi tiết các điều kiện và hàm kích hoạt chuyển đổi trạng thái đơn hàng được tổng hợp trong Bảng 3.13:")

# Table 3.13
headers_3_13 = ["Trạng thái xuất phát", "Trạng thái đích", "Hàm / Sự kiện kích hoạt", "Tác nhân & Điều kiện ràng buộc"]
widths_3_13 = [Inches(1.6), Inches(1.5), Inches(1.9), Inches(2.0)]
rows_3_13 = [
    ["None", "Paid", "checkout()", "Khách hàng thanh toán đơn hàng vật lý (instant = false). Tiền giữ trong Escrow."],
    ["None", "Completed", "checkout()", "Khách hàng thanh toán đơn hàng số (instant = true). Tiền giải ngân tức thời."],
    ["Paid", "Shipped", "markShipped()", "Người bán cập nhật mã vận đơn giao hàng."],
    ["Shipped", "Completed", "confirmDelivery()", "Khách hàng xác nhận đã nhận hàng thành công."],
    ["Shipped", "Completed", "claimPayment()", "Người bán tự nhận tiền sau thời hạn 14 ngày (confirmWindow)."],
    ["Paid", "Refunded", "cancelOrder()", "Khách hàng hủy đơn lấy lại tiền sau thời hạn 7 ngày người bán chưa giao."],
    ["Paid / Shipped", "Refunded", "refundOrder()", "Người bán chủ động hoàn tiền cho khách hàng."],
    ["Paid / Shipped", "Disputed", "openDispute()", "Khách hàng mở khiếu nại yêu cầu can thiệp xử lý."],
    ["Disputed", "Resolved", "resolveDispute()", "Quản trị viên (Admin) phân xử chia tiền theo tỷ lệ phần trăm."],
    ["Disputed", "Refunded", "refundOrder()", "Người bán chấp nhận hoàn tiền toàn bộ giải quyết khiếu nại."]
]
t13 = doc.add_table(rows=1, cols=4)
format_table(t13, widths_3_13, headers_3_13, rows_3_13)
add_caption("Bảng 3.13: Bảng chuyển đổi trạng thái đơn hàng trong Smart Contract")

# ----------------- SECTION 3.7 -----------------
add_heading_1("3.7. KẾT LUẬN PHẦN PHÂN TÍCH YÊU CẦU")

add_p("Phần phân tích yêu cầu đã làm rõ toàn diện bài toán nghiệp vụ thanh toán xuyên biên giới ứng dụng công nghệ chuỗi khối, chỉ rõ các hạn chế của phương thức thanh toán truyền thống và chứng minh tính ưu việt của giải pháp kết hợp Stablecoin với Chainlink Price Feeds. Thông qua danh mục 12 yêu cầu chức năng (FR) và 6 yêu cầu phi chức năng (NFR), cùng hệ thống các biểu đồ Use Case, sơ đồ phân rã chức năng, biểu đồ máy trạng thái và 8 bảng đặc tả chi tiết, hệ thống đã thiết lập một nền tảng yêu cầu phần mềm vững chắc và mạch lạc. Đây là cơ sở tiền đề kỹ thuật trực tiếp để bước vào giai đoạn thiết kế kiến trúc và hiện thực hóa mã nguồn trong các phần tiếp theo.")

# Save Document
doc.save(DOC_PATH)
print("Document saved successfully to:", DOC_PATH)
