import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

DOC_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "BaoCao_MucLuc.docx")

doc = docx.Document()

# ----------------- CẤU HÌNH LỀ TRANG (CHUẨN TCVN) -----------------
for section in doc.sections:
    section.top_margin = Inches(0.98)     # 2.5 cm
    section.bottom_margin = Inches(0.98)  # 2.5 cm
    section.left_margin = Inches(1.18)    # 3.0 cm
    section.right_margin = Inches(0.79)   # 2.0 cm

COLOR_BLACK = RGBColor(0, 0, 0)
RIGHT_TAB_POS = Inches(6.30) # Vị trí căn lề phải tương ứng lề trang A4

# TIÊU ĐỀ MỤC LỤC
p_title = doc.add_paragraph()
p_title.paragraph_format.space_before = Pt(0)
p_title.paragraph_format.space_after = Pt(14)
p_title.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_title.paragraph_format.first_line_indent = Inches(0)
r_title = p_title.add_run("MỤC LỤC")
r_title.font.name = 'Times New Roman'
r_title.font.size = Pt(16)
r_title.font.bold = True
r_title.font.color.rgb = COLOR_BLACK

def add_toc_line(title, page_num, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.first_line_indent = Inches(0)
    p.paragraph_format.tab_stops.add_tab_stop(RIGHT_TAB_POS, WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
    
    if level == 1:
        p.paragraph_format.left_indent = Inches(0)
        p.paragraph_format.space_before = Pt(5)
        p.paragraph_format.space_after = Pt(2)
        r_text = p.add_run(f"{title}\t")
        r_text.font.name = 'Times New Roman'
        r_text.font.size = Pt(12.5)
        r_text.font.bold = True
        r_text.font.color.rgb = COLOR_BLACK
        
        r_num = p.add_run(str(page_num))
        r_num.font.name = 'Times New Roman'
        r_num.font.size = Pt(12.5)
        r_num.font.bold = True
        r_num.font.color.rgb = COLOR_BLACK
    elif level == 2:
        p.paragraph_format.left_indent = Inches(0.25)
        p.paragraph_format.space_before = Pt(1.5)
        p.paragraph_format.space_after = Pt(1.5)
        r_text = p.add_run(f"{title}\t")
        r_text.font.name = 'Times New Roman'
        r_text.font.size = Pt(12)
        r_text.font.color.rgb = COLOR_BLACK
        
        r_num = p.add_run(str(page_num))
        r_num.font.name = 'Times New Roman'
        r_num.font.size = Pt(12)
        r_num.font.color.rgb = COLOR_BLACK
    elif level == 3:
        p.paragraph_format.left_indent = Inches(0.50)
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        r_text = p.add_run(f"{title}\t")
        r_text.font.name = 'Times New Roman'
        r_text.font.size = Pt(11.5)
        r_text.font.color.rgb = COLOR_BLACK
        
        r_num = p.add_run(str(page_num))
        r_num.font.name = 'Times New Roman'
        r_num.font.size = Pt(11.5)
        r_num.font.color.rgb = COLOR_BLACK
    return p

# DANH MỤC MỤC LỤC CHI TIẾT THEO ĐÚNG ĐỀ TÀI VÀ HỆ THỐNG ĐÃ CÀI ĐẶT
toc_items = [
    ("MỞ ĐẦU", 3, 1),
    ("1. Đặt vấn đề và tính cấp thiết của đề tài", 3, 2),
    ("2. Mục tiêu nghiên cứu", 4, 2),
    ("3. Đối tượng và phạm vi nghiên cứu", 4, 2),
    ("4. Phương pháp nghiên cứu", 4, 2),
    ("5. Bố cục của báo cáo", 5, 2),

    ("CHƯƠNG 1. CƠ SỞ LÝ THUYẾT", 6, 1),
    ("1.1. Tổng quan về công nghệ Blockchain và Smart Contract", 6, 2),
    ("1.2. Đồng tiền ổn định (Stablecoin) trong thanh toán xuyên biên giới", 7, 2),
    ("1.3. Mạng lưới Oracle phi tập trung và Chainlink Price Feeds", 8, 2),
    ("1.4. Các công cụ và nền tảng phát triển hệ thống", 9, 2),

    ("CHƯƠNG 2. PHÂN TÍCH YÊU CẦU", 11, 1),
    ("2.1. Khảo sát bài toán thanh toán quốc tế và thương mại điện tử", 11, 2),
    ("2.2. Yêu cầu của hệ thống", 11, 2),
    ("2.2.1. Yêu cầu chức năng", 12, 3),
    ("2.2.2. Yêu cầu phi chức năng", 13, 3),
    ("2.3. Xác định các tác nhân trong hệ thống", 13, 2),
    ("2.4. Biểu đồ Use Case tổng thể", 14, 2),
    ("2.5. Bảng đặc tả chi tiết các Use Case chính", 15, 2),
    ("2.6. Biểu đồ chuyển trạng thái đơn hàng", 17, 2),
    ("2.7. Kết luận phần phân tích yêu cầu", 18, 2),

    ("CHƯƠNG 3. THIẾT KẾ HỆ THỐNG", 19, 1),
    ("3.1. Kiến trúc tổng thể hệ thống", 19, 2),
    ("3.2. Thiết kế chi tiết Smart Contract", 20, 2),
    ("3.2.1. Hợp đồng quy đổi tỷ giá PriceConverter", 20, 3),
    ("3.2.2. Hợp đồng sàn thương mại điện tử và ký quỹ Marketplace", 21, 3),
    ("3.3. Thiết kế các luồng xử lý nghiệp vụ", 22, 2),
    ("3.4. Thiết kế máy trạng thái và cơ chế ký quỹ Escrow", 23, 2),
    ("3.5. Thiết kế Backend Indexer và dịch vụ Off-ramp", 24, 2),
    ("3.6. Thiết kế giao diện người dùng phân tán (DApp)", 25, 2),
    ("3.7. Kết luận phần thiết kế hệ thống", 26, 2),

    ("CHƯƠNG 4. CÀI ĐẶT HỆ THỐNG", 27, 1),
    ("4.1. Môi trường phát triển và cấu hình hệ thống", 27, 2),
    ("4.1.1. Cấu hình môi trường Node.js và Hardhat", 27, 3),
    ("4.1.2. Kịch bản triển khai và khởi tạo dữ liệu mẫu tự động", 28, 3),
    ("4.2. Cài đặt các hợp đồng thông minh (Smart Contracts)", 29, 2),
    ("4.2.1. Cài đặt hợp đồng quy đổi tỷ giá PriceConverter.sol", 29, 3),
    ("4.2.2. Cài đặt hợp đồng sàn và cổng thanh toán Marketplace.sol", 30, 3),
    ("4.2.3. Cài đặt các hợp đồng giả lập MockERC20 và MockV3Aggregator", 31, 3),
    ("4.3. Cài đặt hệ thống dịch vụ Backend và Indexer", 32, 2),
    ("4.3.1. Cài đặt dịch vụ đồng bộ sự kiện chuỗi khối (Indexer)", 32, 3),
    ("4.3.2. Cài đặt module chi trả Off-ramp tự động (MockOfframpProvider)", 33, 3),
    ("4.4. Cài đặt ứng dụng giao diện phân tán (Frontend DApp)", 34, 2),
    ("4.4.1. Tầng ngữ cảnh kết nối ví và hợp đồng (AppContext)", 34, 3),
    ("4.4.2. Trang mua hàng và định giá đa ngoại tệ (Shop.jsx)", 35, 3),
    ("4.4.3. Trang theo dõi đơn hàng và trạng thái ký quỹ (Orders.jsx)", 35, 3),
    ("4.4.4. Kênh người bán, quản trị viên và giám sát Oracle", 36, 3),
    ("4.5. Kết luận Chương 4", 37, 2),

    ("CHƯƠNG 5. KIỂM THỬ VÀ ĐÁNH GIÁ", 38, 1),
    ("5.1. Mục tiêu và chiến lược kiểm thử", 38, 2),
    ("5.1.1. Phạm vi và tiêu chí đánh giá chất lượng", 38, 3),
    ("5.1.2. Môi trường và công cụ thực thi kiểm thử", 39, 3),
    ("5.2. Kiểm thử đơn vị và tích hợp hợp đồng thông minh", 39, 2),
    ("5.2.1. Kiểm thử module định giá và Oracle (PriceConverter.test.js)", 39, 3),
    ("5.2.2. Kiểm thử sàn giao dịch và ký quỹ Escrow (Marketplace.test.js)", 40, 3),
    ("5.3. Kiểm thử dịch vụ Backend và tích hợp đồng bộ", 41, 2),
    ("5.3.1. Kiểm thử tái lập trạng thái và xử lý sự kiện Indexer", 41, 3),
    ("5.3.2. Kiểm thử cơ chế chi trả Off-ramp và Webhook thông báo", 41, 3),
    ("5.4. Đo lường và đánh giá chi phí Gas trên Blockchain", 42, 2),
    ("5.4.1. Thống kê chi phí Gas tiêu hao của các hàm nghiệp vụ", 42, 3),
    ("5.4.2. Hiệu quả tối ưu hóa chi phí thông qua viaIR và Optimizer", 43, 3),
    ("5.5. Đánh giá và so sánh với các phương thức thanh toán truyền thống", 43, 2),
    ("5.5.1. So sánh về thời gian xử lý và tốc độ quyết toán", 43, 3),
    ("5.5.2. So sánh về chi phí giao dịch và tỷ giá quy đổi ngoại tệ", 44, 3),
    ("5.5.3. Đánh giá tính an toàn tài sản và khả năng phòng ngừa rủi ro", 45, 3),

    ("CHƯƠNG 6. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN", 46, 1),
    ("6.1. Các kết quả đã đạt được của đề tài", 46, 2),
    ("6.1.1. Về mặt lý thuyết và mô hình giải pháp", 46, 3),
    ("6.1.2. Về mặt sản phẩm phần mềm và thực nghiệm", 47, 3),
    ("6.2. Những hạn chế còn tồn tại", 47, 2),
    ("6.2.1. Phụ thuộc vào tính thanh khoản của đối tác Off-ramp", 47, 3),
    ("6.2.2. Chi phí phí gas trên mạng chính và trải nghiệm người dùng Web3", 48, 3),
    ("6.3. Hướng phát triển trong tương lai", 48, 2),
    ("6.3.1. Triển khai mở rộng đa chuỗi và giải pháp Layer 2 Rollups", 48, 3),
    ("6.3.2. Ứng dụng trừu tượng hóa tài khoản Account Abstraction ERC-4337", 49, 3),
    ("6.3.3. Tích hợp giao thức định tuyến thanh toán liên chuỗi Chainlink CCIP", 49, 3),

    ("TÀI LIỆU THAM KHẢO", 50, 1)
]

for title, page, lvl in toc_items:
    add_toc_line(title, page, level=lvl)

try:
    doc.save(DOC_PATH)
    print("BaoCao_MucLuc.docx generated successfully at:", DOC_PATH)
except PermissionError:
    fallback = os.path.join(os.path.dirname(os.path.dirname(__file__)), "BaoCao_MucLuc_CapNhat.docx")
    doc.save(fallback)
    print("Saved to fallback at:", fallback)
