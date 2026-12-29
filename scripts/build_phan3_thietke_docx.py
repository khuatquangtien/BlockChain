import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls

DOC_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "BaoCao_Phan3_ThietKeHeThong.docx")
IMG_DIR = os.path.join(os.path.dirname(__file__), "diagram_output")

doc = docx.Document()

# ----------------- PAGE MARGINS (TCVN) -----------------
for section in doc.sections:
    section.top_margin = Inches(0.98)     # 2.5 cm
    section.bottom_margin = Inches(0.98)  # 2.5 cm
    section.left_margin = Inches(1.18)    # 3.0 cm
    section.right_margin = Inches(0.79)   # 2.0 cm

# ----------------- STYLES & COLORS -----------------
COLOR_PRIMARY = RGBColor(30, 58, 138)    # #1E3A8A Navy
COLOR_SECONDARY = RGBColor(37, 99, 235)  # #2563EB Blue
COLOR_TEXT = RGBColor(15, 23, 42)        # #0F172A

normal_style = doc.styles['Normal']
normal_style.font.name = 'Times New Roman'
normal_style.font.size = Pt(13)
normal_style.font.color.rgb = COLOR_TEXT
normal_style.paragraph_format.line_spacing = 1.3
normal_style.paragraph_format.space_after = Pt(6)

def set_cell_background(cell, hex_color):
    shading_elm = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading_elm)

def set_cell_margins(cell, top=100, bottom=100, left=140, right=140):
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
    p.paragraph_format.first_line_indent = Inches(0)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(15)
    run.font.bold = True
    run.font.color.rgb = COLOR_PRIMARY
    return p

def add_heading_2(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(11)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.first_line_indent = Inches(0)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(13.5)
    run.font.bold = True
    run.font.color.rgb = COLOR_SECONDARY
    return p

def add_heading_3(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(9)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.first_line_indent = Inches(0)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(13)
    run.font.bold = True
    run.font.italic = True
    run.font.color.rgb = COLOR_TEXT
    return p

# ĐOẠN VĂN VỚI THỤT ĐẦU DÒNG 1.27 CM (FIRST LINE INDENT) NHƯ TRÊN THƯỚC ĐO WORD
def add_body_p(text):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.3
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Inches(0)
    p.paragraph_format.first_line_indent = Inches(0.5)  # 1.27 cm chuẩn thước đo
    r = p.add_run(text)
    r.font.name = 'Times New Roman'
    r.font.size = Pt(13)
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
    r.font.color.rgb = RGBColor(71, 85, 105)
    return p

def format_table(table, col_widths, headers, rows):
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    # Header Row
    hdr_cells = table.rows[0].cells
    for i, title in enumerate(headers):
        hdr_cells[i].text = title
        set_cell_background(hdr_cells[i], "1E3A8A")
        set_cell_margins(hdr_cells[i], top=120, bottom=120, left=140, right=140)
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Inches(0)
        for r in p.runs:
            r.font.name = 'Times New Roman'
            r.font.size = Pt(11)
            r.font.bold = True
            r.font.color.rgb = RGBColor(255, 255, 255)

    # Data Rows
    for r_idx, row_data in enumerate(rows):
        row_cells = table.add_row().cells
        bg_color = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_data):
            row_cells[c_idx].text = str(val)
            set_cell_background(row_cells[c_idx], bg_color)
            set_cell_margins(row_cells[c_idx], top=90, bottom=90, left=130, right=130)
            p = row_cells[c_idx].paragraphs[0]
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.first_line_indent = Inches(0)
            if c_idx == 0 or len(str(val)) < 14:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            for r in p.runs:
                r.font.name = 'Times New Roman'
                r.font.size = Pt(10.5)

    for row in table.rows:
        for idx, width in enumerate(col_widths):
            row.cells[idx].width = width

print("Writing Title...")
p_title = doc.add_paragraph()
p_title.paragraph_format.space_before = Pt(0)
p_title.paragraph_format.space_after = Pt(14)
p_title.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_title.paragraph_format.first_line_indent = Inches(0)

r1 = p_title.add_run("BÁO CÁO CHUYÊN ĐỀ TỐT NGHIỆP / ĐỒ ÁN BLOCKCHAIN\n")
r1.font.size = Pt(13)
r1.font.bold = True
r1.font.color.rgb = RGBColor(71, 85, 105)
r2 = p_title.add_run("ĐỀ TÀI: XÂY DỰNG HỆ THỐNG THANH TOÁN XUYÊN BIÊN GIỚI VỚI STABLECOIN\n\n")
r2.font.size = Pt(15)
r2.font.bold = True
r2.font.color.rgb = COLOR_PRIMARY
r3 = p_title.add_run("PHẦN 3: THIẾT KẾ HỆ THỐNG")
r3.font.size = Pt(18)
r3.font.bold = True
r3.font.color.rgb = COLOR_PRIMARY

# ----------------- SECTION 3.1 -----------------
add_heading_1("3.1. KIẾN TRÚC TỔNG THỂ HỆ THỐNG (SYSTEM ARCHITECTURE)")

add_heading_2("3.1.1. Mô hình kiến trúc 3 tầng phân tán")
add_body_p("Để đáp ứng các yêu cầu khắt khe về tính phi tập trung, tốc độ xử lý và trải nghiệm người dùng trong bài toán thanh toán quốc tế, hệ thống GlobalMart được thiết kế theo mô hình kiến trúc ba tầng phân tán (3-tier Decentralized Architecture). Mô hình này phân tách rạch ròi giữa tầng trình diễn tương tác với người dùng cuối, tầng dịch vụ phụ trợ ngoại chuỗi và tầng thực thi logic tài chính bất biến trên chuỗi khối.")

add_body_p("Tầng đầu tiên là Tầng trình diễn (Presentation Tier - Frontend DApp), được xây dựng dưới dạng một ứng dụng trang đơn (Single Page Application) sử dụng thư viện React kết hợp công cụ đóng gói Vite. Tầng này chịu trách nhiệm cung cấp giao diện trực quan cho người mua và người bán, quản lý kết nối ví điện tử Web3 thông qua thư viện Ethers.js v6, đồng thời tự động tính toán hiển thị quy đổi tỷ giá ngoại tệ theo thời gian thực để mang lại trải nghiệm tiện lợi nhất cho người sử dụng.")

add_body_p("Tầng thứ hai là Tầng trung gian dịch vụ (Application Services Tier - Backend Indexer), được phát triển trên nền tảng Node.js và Express. Tầng này không trực tiếp nắm giữ hay can thiệp vào tài sản tài chính của người dùng mà đóng vai trò như một bộ lắng nghe và lập chỉ mục sự kiện (Blockchain Event Indexer). Bằng cách liên tục quét các khối mới, tầng backend duy trì một bộ nhớ đệm trạng thái đồng bộ từ chuỗi khối, cung cấp các giao diện lập trình ứng dụng RESTful API có tốc độ phản hồi tính bằng mili-giây cho giao diện người dùng, đồng thời tự động kích hoạt tiến trình quyết toán chuyển tiền về ngân hàng ngoài chuỗi (Off-ramp) khi phát hiện đơn hàng đã hoàn tất.")

add_body_p("Tầng thứ ba và là trái tim của toàn bộ hệ thống là Tầng chuỗi khối và hợp đồng thông minh (Decentralized Blockchain Tier). Tầng này bao gồm tập hợp các Smart Contract được viết bằng ngôn ngữ Solidity, chạy trực tiếp trong môi trường máy ảo Ethereum (EVM). Mọi trạng thái tài sản, tiền mã hóa ký quỹ, tỷ giá tham chiếu và phán quyết tranh chấp đều được lưu trữ và thực thi bất biến tại tầng này, đảm bảo tính minh bạch tuyệt đối và loại bỏ hoàn toàn khả năng gian lận từ bất kỳ bên trung gian nào.")

# Insert Architecture Image
img_arch = os.path.join(IMG_DIR, "fig_3_architecture.png")
if os.path.exists(img_arch):
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.first_line_indent = Inches(0)
    p_img.add_run().add_picture(img_arch, width=Inches(6.4))
    add_caption("Hình 3.1: Sơ đồ kiến trúc tổng thể 3 tầng của hệ thống GlobalMart")

add_heading_2("3.1.2. Cơ chế đồng bộ hóa dữ liệu On-chain và Off-chain")
add_body_p("Một trong những thách thức lớn nhất của các ứng dụng Web3 là độ trễ khi đọc dữ liệu trực tiếp từ các nút mạng chuỗi khối (RPC Nodes), đặc biệt là khi giao diện cần hiển thị danh sách hàng trăm sản phẩm và đơn hàng kèm theo các thông tin tổng hợp. Để giải quyết vấn đề này, hệ thống thiết kế cơ chế đồng bộ theo mô hình hướng sự kiện (Event-driven Synchronization). Trong mô hình này, chuỗi khối đóng vai trò là Nguồn sự thật duy nhất (Single Source of Truth), trong khi bộ nhớ đệm của Backend Indexer đóng vai trò là tầng đọc dữ liệu tốc độ cao (Read-optimized Cache).")

add_body_p("Mỗi khi một giao dịch thay đổi trạng thái diễn ra trên chuỗi khối (như đăng ký người bán, niêm yết sản phẩm, thanh toán hay giải ngân), Smart Contract sẽ phát ra các sự kiện tương ứng kèm theo dữ liệu định danh được đánh chỉ mục. Dịch vụ Indexer ở backend định kỳ thăm dò khối mới nhất thông qua hàm queryFilter('*', fromBlock, toBlock), giải mã dữ liệu sự kiện và cập nhật ngay lập tức vào bộ nhớ RAM. Khi dịch vụ máy chủ khởi động lại sau sự cố, thuật toán quét sẽ tự động truy vấn ngược từ khối bắt đầu triển khai hợp đồng (startBlock) để tái lập chính xác 100% dữ liệu mà không cần phụ thuộc vào bất kỳ cơ sở dữ liệu quan hệ truyền thống nào.")

# ----------------- SECTION 3.2 -----------------
add_heading_1("3.2. THIẾT KẾ CHI TIẾT SMART CONTRACTS")

add_heading_2("3.2.1. Cấu trúc tổng thể và quan hệ giữa các hợp đồng")
add_body_p("Hệ sinh thái Smart Contract của GlobalMart được thiết kế theo nguyên lý kiến trúc mô-đun hóa cao, phân tách độc lập giữa mô-đun định giá quy đổi tỷ giá và mô-đun quản lý giao dịch thương mại. Kiến trúc bao gồm hai hợp đồng thông minh chính là PriceConverter.sol và Marketplace.sol, cùng hai hợp đồng phụ trợ thử nghiệm là MockV3Aggregator.sol và MockERC20.sol.")

add_body_p("Mối quan hệ giữa các hợp đồng được thiết kế lỏng lẻo thông qua việc tham chiếu địa chỉ và giao diện tương tác. Hợp đồng Marketplace.sol nắm giữ địa chỉ của hợp đồng PriceConverter.sol và đồng Stablecoin IERC20. Khi người dùng thực hiện mua sắm, Marketplace.sol sẽ ủy quyền việc tính toán chuyển đổi ngoại tệ sang Stablecoin cho PriceConverter.sol. Thiết kế này mang lại khả năng nâng cấp linh hoạt: khi cần hỗ trợ thêm mạng lưới Oracle mới hoặc cập nhật công thức tính phí, quản trị viên chỉ cần triển khai bản hợp đồng chuyển đổi mới và trỏ địa chỉ tham chiếu mà không làm gián đoạn hay ảnh hưởng đến dữ liệu ký quỹ của hợp đồng Marketplace.sol.")

add_heading_2("3.2.2. Thiết kế hợp đồng quy đổi tỷ giá PriceConverter.sol")
add_body_p("Hợp đồng PriceConverter.sol đóng vai trò là cổng giao tiếp trực tiếp với mạng lưới Chainlink Oracle. Hợp đồng này kế thừa mẫu quản trị Ownable từ thư viện OpenZeppelin, quản lý một bảng ánh xạ danh mục các loại tiền tệ được hỗ trợ (mapping(bytes32 => Currency) public currencies) cùng nguồn cấp dữ liệu Oracle riêng biệt cho đồng Stablecoin (AggregatorV3Interface public stablecoinFeed).")

add_body_p("Cấu trúc dữ liệu Currency trong hợp đồng được thiết kế lưu trữ địa chỉ hợp đồng feed của Chainlink theo chuẩn AggregatorV3Interface, số chữ số thập phân của đồng tiền pháp định đó (decimals: VND = 0, USD = 2, JPY = 0, EUR = 2), ngưỡng trễ tối đa của giá (maxStaleness) và cờ trạng thái kích hoạt (enabled). Khi thực hiện đọc giá qua hàm nội bộ _read(), hợp đồng sẽ giải mã bộ dữ liệu trả về từ latestRoundData() và thực thi hai bước kiểm tra an toàn nghiêm ngặt: thứ nhất, giá trị trả về answer phải lớn hơn 0 và số vòng trả về answeredInRound không được nhỏ hơn roundId để chống dữ liệu rác; thứ hai, hiệu số giữa nhãn thời gian của khối block.timestamp và thời điểm cập nhật updatedAt không được vượt quá maxStaleness để triệt tiêu hoàn toàn rủi ro dữ liệu tỷ giá quá hạn.")

add_body_p("Thuật toán quy đổi fiatToToken() được thiết kế theo công thức toán học số nguyên chuẩn mực nhằm tránh sai số làm tròn của số học dấu phẩy động. Công thức được biểu diễn tổng quát như sau: Số Stablecoin = (Số tiền fiat * Giá CUR/USD * 10^(decimalsToken + decimalsFeedUSDC)) / (Giá USDC/USD * 10^(decimalsFiat + decimalsFeedCUR)). Đặc biệt, phép chia trong thuật toán được áp dụng chế độ làm tròn lên (Rounding.Ceil) thông qua thư viện Math.mulDiv của OpenZeppelin, đảm bảo người bán không bao giờ bị nhận thiếu dù chỉ một đơn vị vi lượng nhỏ nhất của Stablecoin do ảnh hưởng của phép chia số nguyên.")

add_heading_2("3.2.3. Thiết kế hợp đồng sàn giao dịch và cổng thanh toán Marketplace.sol")
add_body_p("Hợp đồng Marketplace.sol kế thừa đồng thời bốn lớp cơ sở vững chắc từ OpenZeppelin bao gồm Ownable (kiểm soát quyền quản trị), Pausable (cơ chế ngắt khẩn cấp), ReentrancyGuard (chống tấn công tái nhập) và sử dụng SafeERC20 cho giao diện IERC20. Hợp đồng định nghĩa ba cấu trúc dữ liệu cốt lõi lưu trữ vĩnh viễn trên không gian lưu trữ của chuỗi khối (Storage):")

add_body_p("Thứ nhất là cấu trúc Seller lưu trữ thông tin nhà bán lẻ bao gồm: tên cửa hàng (name), quốc gia (country), mã định danh tiền tệ thụ hưởng (payoutCurrency: bytes32), trạng thái đăng ký và hoạt động (registered, active), tổng doanh thu lũy kế nhận được sau khi trừ phí (totalRevenue) và số lượng đơn hàng hoàn tất (completedOrders).")

add_body_p("Thứ hai là cấu trúc Product đại diện cho hàng hóa được niêm yết: định danh sản phẩm (id), địa chỉ ví người bán (seller), tiêu đề sản phẩm (title), mô tả (description), biểu tượng hình ảnh (imageUrl), giá niêm yết theo số nguyên nhỏ nhất của nội tệ (price), mã tiền tệ niêm yết (currency: bytes32), số lượng tồn kho (stock), cờ phân loại hàng số hay hàng vật lý (instant) và trạng thái hiển thị (active).")

add_body_p("Thứ ba là cấu trúc Order quản lý toàn bộ vòng đời của một đơn thanh toán: mã đơn hàng (id), mã sản phẩm (productId), địa chỉ ví người mua (buyer), địa chỉ ví người bán (seller), số lượng mua (quantity), tổng tiền niêm yết (fiatAmount), mã tiền tệ (currency), số Stablecoin thực tế thanh toán (tokenAmount), phí sàn khấu trừ (fee), tỷ giá Chainlink ghi nhận tại thời điểm thanh toán (usdRate, usdRateDecimals), nhãn thời gian tạo đơn và giao hàng (createdAt, shippedAt) và trạng thái đơn hàng (status thuộc kiểu liệt kê OrderStatus).")

add_heading_2("3.2.4. Thiết kế các giải pháp phòng vệ bảo mật và tối ưu hóa Gas")
add_body_p("Nhằm bảo vệ hệ thống trước các lỗ hổng bảo mật phổ biến trên chuỗi khối, Marketplace.sol áp dụng kỹ thuật Checks-Effects-Interactions làm quy chuẩn thiết kế cho mọi hàm nghiệp vụ nhạy cảm liên quan đến tài sản. Trước khi thực hiện chuyển tiền token, hợp đồng luôn thực hiện kiểm tra điều kiện trạng thái thông qua các lệnh require() hoặc biểu thức lỗi tùy chỉnh (Custom Errors), sau đó cập nhật ngay lập tức các biến trạng thái nội bộ (như chuyển OrderStatus sang Completed hoặc trừ tồn kho stock), và cuối cùng mới gọi lệnh chuyển token qua SafeERC20.safeTransfer(). Mô hình này kết hợp cùng bộ điều chỉnh nonReentrant của ReentrancyGuard ngăn chặn triệt để mọi nỗ lực khai thác tấn công tái nhập đệ quy.")

add_body_p("Để tối ưu hóa chi phí Gas cho người dùng, các trường dữ liệu số nguyên trong các cấu trúc struct được thu gọn kích thước phù hợp (như uint64 cho các mốc thời gian timestamp, uint16 cho tỷ lệ phần trăm phí sàn feeBps), cho phép trình biên dịch Solidity tự động đóng gói nhiều biến vào chung một khe bộ nhớ 32-byte (Storage Slot Packing). Bên cạnh đó, hợp đồng kích hoạt tính năng trung gian biên dịch viaIR kết hợp cùng trình tối ưu hóa optimizer 200 runs trong cấu hình Hardhat, giúp sinh ra mã byte tối ưu nhất cho các biểu thức toán học phức tạp.")

# ----------------- SECTION 3.3 -----------------
add_heading_1("3.3. THIẾT KẾ CÁC LUỒNG NGHIỆP VỤ VÀ BIỂU ĐỒ TUẦN TỰ (SEQUENCE DIAGRAMS)")

add_heading_2("3.3.1. Luồng Báo giá và Thanh toán tức thời (Instant Settlement Flow)")
add_body_p("Luồng thanh toán tức thời được áp dụng chuyên biệt cho các sản phẩm nội dung số, khóa học trực tuyến hoặc phần mềm (instant = true). Trong luồng này, ngay khi người mua gửi giao dịch thanh toán thành công, hệ thống sẽ thực hiện thanh toán dứt điểm on-chain: hợp đồng thông minh tự động khấu trừ phí sàn chuyển vào địa chỉ Treasury, đồng thời chuyển toàn bộ số tiền Stablecoin còn lại thẳng vào ví của người bán mà không cần qua bất kỳ bước lưu ký trung gian nào. Đơn hàng chuyển sang trạng thái Completed ngay trong cùng một khối giao dịch, đạt đúng tiêu chí thanh toán tức thời xuyên biên giới của đề tài.")

add_heading_2("3.3.2. Luồng Ký quỹ Escrow và Quyết toán Off-ramp (Escrow & Settlement Flow)")
add_body_p("Đối với các sản phẩm vật lý đòi hỏi quy trình đóng gói và vận chuyển quốc tế dài ngày, hệ thống thiết kế luồng xử lý ký quỹ bảo vệ đa bước (Multi-step Escrow Flow) kết hợp cùng dịch vụ quyết toán ngân hàng tự động. Trình tự tương tác giữa các thành phần được thể hiện chi tiết trong Biểu đồ tuần tự (Hình 3.2):")

# Insert Sequence Diagram Image
img_seq = os.path.join(IMG_DIR, "fig_3_sequence_escrow.png")
if os.path.exists(img_seq):
    p_img2 = doc.add_paragraph()
    p_img2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img2.paragraph_format.first_line_indent = Inches(0)
    p_img2.add_run().add_picture(img_seq, width=Inches(6.4))
    add_caption("Hình 3.2: Biểu đồ tuần tự luồng Ký quỹ Escrow và Quyết toán Off-ramp tự động")

add_body_p("Toàn bộ tiến trình diễn ra theo 11 bước mạch lạc: (1) Khách hàng chọn sản phẩm trên giao diện; (2) Frontend gửi yêu cầu báo giá on-chain quote(); (3) Marketplace gọi PriceConverter tính toán chuyển đổi tỷ giá dựa trên dữ liệu mới nhất từ Chainlink; (4) và (5) Báo giá chính xác được trả về và hiển thị minh bạch cho khách hàng; (6) Khách hàng ký giao dịch checkout() ủy thác chuyển Stablecoin vào hợp đồng Marketplace, tiền được khóa an toàn và phát ra sự kiện OrderPaid; (7) Backend Indexer bắt sự kiện và cập nhật trạng thái đơn hàng; (8) Người bán giao hàng cho đơn vị vận chuyển và cập nhật mã vận đơn qua hàm markShipped(); (9) Khách hàng nhận được hàng ngoài đời thực và bấm xác nhận qua hàm confirmDelivery(); (10) Hợp đồng tự động giải ngân USDC cho ví người bán, trích phí sàn và phát ra sự kiện OrderCompleted; và (11) Backend Indexer phát hiện sự kiện hoàn tất, tự động gọi dịch vụ Off-ramp quy đổi số USDC vừa giải ngân thành tiền pháp định (VNĐ) và tạo lệnh chi trả trực tiếp về tài khoản ngân hàng của người bán.")

# ----------------- SECTION 3.4 -----------------
add_heading_1("3.4. THIẾT KẾ MÁY TRẠNG THÁI ĐƠN HÀNG (STATE MACHINE DIAGRAM)")

add_body_p("Để đảm bảo tính toàn vẹn và ngăn chặn các thao tác gọi hàm trái quy tắc trong suốt vòng đời của một đơn hàng, hợp đồng thông minh Marketplace.sol được mô hình hóa thành một máy trạng thái hữu hạn chặt chẽ (Finite State Machine). Máy trạng thái này bao gồm 7 trạng thái xác định với các điều kiện kích hoạt chuyển dịch duy nhất:")

# Insert State Machine Image
img_sm = os.path.join(IMG_DIR, "fig_3_6_order_state_machine.png")
if os.path.exists(img_sm):
    p_img3 = doc.add_paragraph()
    p_img3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img3.paragraph_format.first_line_indent = Inches(0)
    p_img3.add_run().add_picture(img_sm, width=Inches(6.2))
    add_caption("Hình 3.3: Sơ đồ máy trạng thái đơn hàng trong Smart Contract Marketplace")

add_body_p("Chi tiết các quy tắc chuyển dịch trạng thái, tác nhân có thẩm quyền và hàm thực thi được đặc tả cụ thể trong Bảng 3.1:")

# Table 3.1: State Transitions
headers_3_1 = ["Trạng thái ban đầu", "Trạng thái đích", "Hàm kích hoạt (Solidity)", "Tác nhân & Điều kiện ràng buộc kỹ thuật"]
widths_3_1 = [Inches(1.5), Inches(1.5), Inches(1.8), Inches(2.2)]
rows_3_1 = [
    ["None", "Paid", "checkout()", "Khách hàng mua hàng vật lý (instant=false). Tiền USDC chuyển vào lưu ký tại địa chỉ hợp đồng."],
    ["None", "Completed", "checkout()", "Khách hàng mua hàng số (instant=true). Tiền USDC giải ngân tức thời cho người bán và ví sàn."],
    ["Paid", "Shipped", "markShipped(id, trk)", "Người bán sở hữu đơn hàng cập nhật mã vận đơn. Ghi nhận nhãn thời gian shippedAt."],
    ["Shipped", "Completed", "confirmDelivery(id)", "Người mua xác nhận đã nhận hàng. Hợp đồng giải ngân tiền cho người bán."],
    ["Shipped", "Completed", "claimPayment(id)", "Người bán tự nhận tiền khi vượt quá thời hạn xác nhận (block.timestamp > shippedAt + 14 ngày)."],
    ["Paid", "Refunded", "cancelOrder(id)", "Khách hàng hủy đơn lấy lại 100% tiền khi quá hạn giao hàng (block.timestamp > createdAt + 7 ngày)."],
    ["Paid / Shipped", "Refunded", "refundOrder(id)", "Người bán chủ động hoàn tiền cho khách (hoàn trả tồn kho nếu đơn ở trạng thái Paid)."],
    ["Paid / Shipped", "Disputed", "openDispute(id, r)", "Khách hàng mở khiếu nại tranh chấp hàng hóa. Khóa mọi thao tác giải ngân."],
    ["Disputed", "Resolved", "resolveDispute(id, %)", "Quản trị viên (Admin) phân xử chia tiền theo tỷ lệ % hoàn khách và % cho người bán."],
    ["Disputed", "Refunded", "refundOrder(id)", "Người bán chấp nhận hoàn tiền 100% cho khách để kết thúc sớm khiếu nại."]
]
t1 = doc.add_table(rows=1, cols=4)
format_table(t1, widths_3_1, headers_3_1, rows_3_1)
add_caption("Bảng 3.1: Ma trận chuyển đổi trạng thái đơn hàng và điều kiện thực thi on-chain")

# ----------------- SECTION 3.5 -----------------
add_heading_1("3.5. THIẾT KẾ BACKEND INDEXER VÀ DỊCH VỤ OFF-RAMP")

add_heading_2("3.5.1. Thiết kế module lập chỉ mục sự kiện chuỗi khối (Indexer)")
add_body_p("Module Indexer được thiết kế như một tiến trình daemon chạy ngầm độc lập trong dịch vụ backend. Module này duy trì hai cấu trúc bảng băm chính trong bộ nhớ RAM bao gồm: Map<id, Product> lưu trữ danh mục sản phẩm và Map<id, Order> lưu trữ danh sách đơn hàng kèm theo lịch sử dòng thời gian (timelines). Định kỳ sau mỗi khoảng thời gian cấu hình POLL_INTERVAL_MS (mặc định 2 giây), module thực hiện phương thức poll() để truy vấn số khối mới nhất từ nút mạng RPC.")

add_body_p("Khi phát hiện khối mới, hàm handle(event) sẽ phân loại và kích hoạt xử lý tương ứng theo tên sự kiện: nếu là ProductListed hoặc ProductUpdated, hệ thống gọi hàm refreshProduct() để nạp dữ liệu từ contract; nếu là OrderPaid, OrderShipped, OrderRefunded hay DisputeOpened, hệ thống gọi refreshOrder() để cập nhật lại trạng thái và ghi nhận một bản ghi sự kiện mới vào dòng thời gian của đơn hàng; nếu là OrderCompleted hoặc DisputeResolved, hệ thống sẽ đưa công việc vào danh sách hàng đợi pendingPayouts để chuẩn bị kích hoạt thủ tục Off-ramp ngân hàng.")

add_heading_2("3.5.2. Thiết kế module thanh quyết toán Off-ramp (MockOfframpProvider)")
add_body_p("Module MockOfframpProvider mô phỏng chuẩn mực quy trình hoạt động của các đối tác chi trả ngoại hối và ngân hàng thương mại được cấp phép. Khi nhận được yêu cầu chi trả requestPayout(), module thực hiện truy vấn hợp đồng PriceConverter thông qua hàm tokenToFiat() để xác định chính xác số tiền nội tệ (VNĐ, EUR, JPY) mà người bán sẽ nhận được tương ứng với lượng Stablecoin thực tế sau khi đã giải ngân.")

add_body_p("Hệ thống tự động áp dụng mức phí dịch vụ thanh quyết toán ngoại chuỗi (mặc định 50 basis points, tương đương 0.5%) để tính ra số tiền thực nhận ròng (netFiat = grossFiat - fee). Đồng thời, module sinh ra một mã định danh chi trả độc nhất (payoutId dạng PO-000001), tạo mã tham chiếu giao dịch ngân hàng giả lập (bankRef dạng BANK-XXXXXXXX) và đóng gói bản ghi thanh toán. Toàn bộ thông tin này được đẩy vào dòng thời gian của đơn hàng trên giao diện và phát thông báo tự động tới hệ thống máy chủ của người bán thông qua giao thức Webhook POST nếu người bán có cấu hình URL nhận thông báo.")

add_heading_2("3.5.3. Thiết kế danh mục các giao diện lập trình ứng dụng RESTful API")
add_body_p("Dịch vụ backend cung cấp một hệ thống API RESTful hoàn chỉnh, hỗ trợ chuẩn định dạng JSON cho mọi tương tác truy vấn dữ liệu từ phía giao diện người dùng. Chi tiết các điểm cuối (Endpoints) được đặc tả trong Bảng 3.2:")

# Table 3.2: API Endpoints
headers_3_2 = ["Phương thức", "Đường dẫn Endpoint", "Tham số truy vấn", "Chức năng nghiệp vụ & Dữ liệu trả về"]
widths_3_2 = [Inches(1.1), Inches(2.2), Inches(1.5), Inches(2.2)]
rows_3_2 = [
    ["GET", "/api/config", "Không", "Trả về địa chỉ các contract đã triển khai, chainId, ABI và danh mục tiền tệ hỗ trợ."],
    ["GET", "/api/rates", "Không", "Trả về tỷ giá thời gian thực từ Chainlink Oracle của toàn bộ các cặp tiền tệ và USDC."],
    ["GET", "/api/products", "seller, all (0/1)", "Lấy danh sách sản phẩm trên sàn, có hỗ trợ lọc theo cửa hàng và trạng thái ẩn/hiện."],
    ["GET", "/api/products/:id", "id (path param)", "Lấy thông tin chi tiết một sản phẩm kèm thông tin hồ sơ của người bán."],
    ["GET", "/api/orders", "buyer, seller, status", "Truy vấn danh sách đơn hàng, hỗ trợ lọc theo người mua, người bán và trạng thái."],
    ["GET", "/api/orders/:id", "id (path param)", "Lấy chi tiết đơn hàng kèm đầy đủ dòng thời gian sự kiện on-chain và mã vận đơn."],
    ["GET", "/api/sellers", "Không", "Danh sách toàn bộ các cửa hàng đã đăng ký kèm doanh thu lũy kế và trạng thái."],
    ["GET", "/api/payouts", "seller (tùy chọn)", "Lịch sử các giao dịch chi trả Off-ramp quy đổi về ngân hàng của người bán."],
    ["GET", "/api/stats", "Không", "Thống kê tổng khối lượng giao dịch sàn, số dư Escrow, tổng phí thu và trạng thái sàn."]
]
t2 = doc.add_table(rows=1, cols=4)
format_table(t2, widths_3_2, headers_3_2, rows_3_2)
add_caption("Bảng 3.2: Danh mục các giao diện lập trình ứng dụng RESTful API của Backend")

# ----------------- SECTION 3.6 -----------------
add_heading_1("3.6. THIẾT KẾ GIAO DIỆN NGƯỜI DÙNG (UI/UX DESIGN)")

add_heading_2("3.6.1. Thiết kế thanh điều hướng và bộ chuyển đổi tài khoản (Header & Wallet)")
add_body_p("Thanh điều hướng Header được thiết kế cố định ở phần trên cùng của ứng dụng với tông màu Dark Navy công nghệ sang trọng (mã gradient #0F172A sang #1E293B). Thanh điều hướng tích hợp các công cụ cốt lõi bao gồm: ô chọn loại tiền tệ hiển thị (cho phép người xem chuyển đổi giá tham khảo toàn bộ sản phẩm sang USD, VND, EUR, JPY hoặc GBP); hộp chọn tài khoản demo định danh theo vai trò (cho phép chuyển đổi tức thì giữa Khách hàng Mỹ #4, Khách hàng Đức #5, Người bán Việt Nam #2, Người bán Nhật Bản #3, Người bán Pháp #6 và Quản trị viên sàn #0); nút kích hoạt ví cá nhân MetaMask; nút vòi nước Faucet nhận nhanh 1.000 mUSDC thử nghiệm; và khối hiển thị số dư ví điện tử với hiệu ứng dạ quang xanh dương nổi bật.")

add_heading_2("3.6.2. Thiết kế phân hệ Khách hàng (Cửa hàng và Đơn mua)")
add_body_p("Giao diện Cửa hàng (Shop) được thiết kế theo dạng lưới thẻ sản phẩm trực quan (Product Cards Grid). Mỗi thẻ hiển thị biểu tượng, tiêu đề, mô tả ngắn gọn, nhãn phân loại (Thanh toán tức thời màu vàng hoặc Escrow bảo vệ màu xanh), số lượng tồn kho, giá niêm yết theo đồng nội tệ của người bán và giá quy đổi ước tính tương đương sang loại tiền tệ người xem đã chọn. Khi bấm Mua ngay, một cửa sổ phương thức (Modal) thanh toán bật lên cho phép khách hàng chọn số lượng mua, chọn biên độ trượt giá cho phép (0.5%, 1.0%, 3.0%), xem báo giá trực tiếp từ Chainlink Oracle và xác nhận giao dịch hai bước (Approve USDC và Checkout).")

add_body_p("Giao diện Đơn mua (Orders) cung cấp cái nhìn toàn diện về lịch sử giao dịch của khách hàng. Mỗi đơn hàng hiển thị đầy đủ thông tin sản phẩm, số lượng, tỷ giá Oracle được khóa tại thời điểm mua, số USDC đã trả và thanh tiến trình dòng thời gian sự kiện on-chain. Tại đây, khách hàng có thể thực hiện các thao tác tương ứng với từng trạng thái: bấm 'Đã nhận hàng' để giải ngân cho người bán, bấm 'Khiếu nại' để mở tranh chấp kèm lý do, hoặc bấm 'Hủy đơn' nếu người bán không chịu giao hàng sau 7 ngày quy định. Đặc biệt trên môi trường thử nghiệm cục bộ, giao diện tích hợp thanh công cụ tua nhanh thời gian (+8 ngày và +15 ngày) giúp người dùng dễ dàng kiểm chứng các logic xử lý quá hạn tự động.")

add_heading_2("3.6.3. Thiết kế phân hệ Người bán và Quản trị viên")
add_body_p("Giao diện Kênh người bán (Seller Dashboard) dành riêng cho các đơn vị kinh doanh, bao gồm khối thống kê tổng doanh thu USDC thực nhận, doanh thu quy đổi tương đương theo nội tệ thụ hưởng và số lượng đơn hàng hoàn tất. Bên cạnh đó, giao diện cung cấp biểu mẫu đăng sản phẩm mới bằng đồng nội tệ, bảng quản lý danh mục hàng hóa đang bán kèm tính năng sửa giá và tồn kho tức thời, danh sách các đơn hàng cần xử lý giao hàng (nhập mã vận đơn) hoặc hoàn tiền, và bảng lịch sử chi trả Off-ramp ghi nhận chi tiết số tiền quy đổi chuyển về tài khoản ngân hàng.")

add_body_p("Giao diện Quản trị viên (Admin Panel) là trung tâm giám sát toàn bộ hoạt động của sàn, bao gồm các chỉ số khối lượng giao dịch tổng, tổng phí sàn đã thu và tổng số dư Stablecoin đang được lưu ký an toàn trong hợp đồng Escrow. Điểm nhấn của phân hệ quản trị là khu vực Phân xử tranh chấp (Dispute Resolution): với các đơn hàng đang khiếu nại, quản trị viên có thể sử dụng thanh trượt trực quan từ 0% đến 100% để phân định tỷ lệ hoàn tiền cho người mua và giải ngân phần còn lại cho người bán, sau đó bấm xác nhận để hợp đồng thông minh tự động phân chia tài sản on-chain.")

# ----------------- SECTION 3.7 -----------------
add_heading_1("3.7. KẾT LUẬN PHẦN THIẾT KẾ HỆ THỐNG")

add_body_p("Phần Thiết kế hệ thống đã hoàn thiện bức tranh kiến trúc toàn diện cho giải pháp thanh toán xuyên biên giới với Stablecoin, hiện thực hóa các yêu cầu đã phân tích thành các mô hình kỹ thuật chi tiết. Bằng việc phân tách rõ ràng cấu trúc ba tầng, thiết kế chi tiết logic Smart Contract bảo đảm an toàn toán học với thư viện OpenZeppelin, tích hợp dữ liệu khách quan từ Chainlink Oracle, mô hình hóa máy trạng thái đơn hàng bất biến và thiết kế dịch vụ Indexer đồng bộ kết hợp giao diện người dùng thân thiện, hệ thống GlobalMart đã sẵn sàng cho giai đoạn cài đặt mã nguồn thực tế và kiểm thử tự động trong các phần tiếp theo của báo cáo.")

doc.save(DOC_PATH)
print("BaoCao_Phan3_ThietKeHeThong.docx generated successfully at:", DOC_PATH)
