import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER

OUTPUT_DIR = os.path.dirname(os.path.dirname(__file__))
FILE_HINHANH = os.path.join(OUTPUT_DIR, "BaoCao_Danhmuc_HinhAnh.docx")
FILE_MUCLUC_FULL = os.path.join(OUTPUT_DIR, "BaoCao_MucLuc.docx")

def setup_page(doc):
    for section in doc.sections:
        section.top_margin = Inches(0.98)     # 2.5 cm
        section.bottom_margin = Inches(0.98)  # 2.5 cm
        section.left_margin = Inches(1.18)    # 3.0 cm
        section.right_margin = Inches(0.79)   # 2.0 cm

RIGHT_TAB_POS = Inches(6.30)
COLOR_BLACK = RGBColor(0, 0, 0)

figures = [
    ("Hình 2.1. Sơ đồ phân rã chức năng hệ thống GlobalMart", 14),
    ("Hình 2.2. Biểu đồ Use Case tổng thể hệ thống thanh toán xuyên biên giới", 15),
    ("Hình 2.3. Biểu đồ chuyển trạng thái đơn hàng (Order State Machine)", 17),
    ("Hình 3.1. Sơ đồ kiến trúc tổng thể hệ thống 3 tầng (Frontend - Backend - Smart Contract)", 19),
    ("Hình 3.2. Biểu đồ tuần tự luồng thanh toán lưu ký ký quỹ (Escrow Sequence Diagram)", 22),
    ("Hình 4.1. Sơ đồ tương tác giữa các Smart Contract trong quá trình quy đổi và thanh toán", 30),
    ("Hình 4.2. Sơ đồ luồng xử lý đồng bộ sự kiện và chi trả Off-ramp tự động trong Backend", 33),
    ("Hình 4.3. Giao diện thực tế Cửa hàng GlobalMart và danh mục sản phẩm đa quốc gia", 35),
    ("Hình 4.4. Giao diện thực tế Quản lý đơn hàng và dòng thời gian thanh toán ký quỹ", 36),
    ("Hình 4.5. Giao diện thực tế Kênh người bán và lịch sử quyết toán ngoại tệ Off-ramp", 37),
    ("Hình 4.6. Giao diện thực tế Bảng điều khiển giám sát Oracle và mô phỏng tỷ giá", 38),
    ("Hình 5.1. Sơ đồ so sánh thời gian quyết toán và tổng chi phí giao dịch giữa SWIFT, PayPal và sàn", 44)
]

tables = [
    ("Bảng 2.1. Danh mục các tác nhân và quyền hạn trong hệ thống", 13),
    ("Bảng 2.2. Đặc tả Use Case UC-01: Mua hàng thanh toán qua Smart Contract", 15),
    ("Bảng 2.3. Đặc tả Use Case UC-02: Xác nhận giao hàng và giải ngân ký quỹ", 16),
    ("Bảng 2.4. Bảng ánh xạ chuyển trạng thái đơn hàng và điều kiện ràng buộc", 17),
    ("Bảng 3.1. Cấu trúc dữ liệu chính trong Smart Contract Marketplace", 21),
    ("Bảng 4.1. Danh mục các công cụ, phiên bản và thư viện sử dụng trong hệ thống", 27),
    ("Bảng 4.2. Danh mục tài khoản thử nghiệm và phân công vai trò trong hệ thống", 28),
    ("Bảng 4.3. Danh mục các hàm nghiệp vụ cốt lõi trong Smart Contract Marketplace", 30),
    ("Bảng 4.4. Bảng ánh xạ xử lý sự kiện chuỗi khối trong dịch vụ Backend Indexer", 33),
    ("Bảng 5.1. Danh mục và kết quả thực thi các ca kiểm thử Smart Contract tự động", 40),
    ("Bảng 5.2. Danh mục kết quả kiểm thử các module dịch vụ Backend và Off-ramp", 41),
    ("Bảng 5.3. Thống kê chi phí Gas thực tế của các hàm giao dịch chính trong hợp đồng", 42),
    ("Bảng 6.1. Bảng tổng kết mức độ hoàn thành các mục tiêu kỹ thuật của đề tài", 47)
]

def add_header_title(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(14)
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Inches(0)
    r = p.add_run(text)
    r.font.name = 'Times New Roman'
    r.font.size = Pt(15)
    r.font.bold = True
    r.font.color.rgb = COLOR_BLACK
    return p

def add_list_item(doc, title, page_num):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.first_line_indent = Inches(0)
    p.paragraph_format.left_indent = Inches(0)
    p.paragraph_format.tab_stops.add_tab_stop(RIGHT_TAB_POS, WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
    
    r_text = p.add_run(f"{title}\t")
    r_text.font.name = 'Times New Roman'
    r_text.font.size = Pt(12)
    r_text.font.color.rgb = COLOR_BLACK
    
    r_num = p.add_run(str(page_num))
    r_num.font.name = 'Times New Roman'
    r_num.font.size = Pt(12)
    r_num.font.bold = True
    r_num.font.color.rgb = COLOR_BLACK
    return p

doc_ha = docx.Document()
setup_page(doc_ha)

add_header_title(doc_ha, "DANH MỤC HÌNH ẢNH")
for fig, page in figures:
    add_list_item(doc_ha, fig, page)

doc_ha.add_paragraph().paragraph_format.space_after = Pt(18)

add_header_title(doc_ha, "DANH MỤC BẢNG BIỂU")
for tbl, page in tables:
    add_list_item(doc_ha, tbl, page)

try:
    doc_ha.save(FILE_HINHANH)
    print("Generated BaoCao_Danhmuc_HinhAnh.docx at:", FILE_HINHANH)
except PermissionError:
    fallback = os.path.join(OUTPUT_DIR, "BaoCao_Danhmuc_HinhAnh_CapNhat.docx")
    doc_ha.save(fallback)
    print("Saved fallback at:", fallback)
