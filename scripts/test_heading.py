import docx
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

doc = docx.Document()

# Configure styles for Heading 1, 2, 3
h1 = doc.styles['Heading 1']
h1.font.name = 'Times New Roman'
h1.font.size = Pt(15)
h1.font.bold = True
h1.font.color.rgb = RGBColor(0, 0, 0)
h1.paragraph_format.space_before = Pt(14)
h1.paragraph_format.space_after = Pt(6)
h1.paragraph_format.first_line_indent = Inches(0)
h1.paragraph_format.left_indent = Inches(0)
h1.paragraph_format.keep_with_next = True

h2 = doc.styles['Heading 2']
h2.font.name = 'Times New Roman'
h2.font.size = Pt(13.5)
h2.font.bold = True
h2.font.color.rgb = RGBColor(0, 0, 0)
h2.paragraph_format.space_before = Pt(11)
h2.paragraph_format.space_after = Pt(4)
h2.paragraph_format.first_line_indent = Inches(0)
h2.paragraph_format.left_indent = Inches(0)
h2.paragraph_format.keep_with_next = True

h3 = doc.styles['Heading 3']
h3.font.name = 'Times New Roman'
h3.font.size = Pt(13)
h3.font.bold = True
h3.font.italic = True
h3.font.color.rgb = RGBColor(0, 0, 0)
h3.paragraph_format.space_before = Pt(9)
h3.paragraph_format.space_after = Pt(3)
h3.paragraph_format.first_line_indent = Inches(0)
h3.paragraph_format.left_indent = Inches(0)
h3.paragraph_format.keep_with_next = True

# Add headings
p1 = doc.add_heading("Chương 4: CÀI ĐẶT HỆ THỐNG", level=1)
p2 = doc.add_heading("4.1. MÔI TRƯỜNG PHÁT TRIỂN VÀ CẤU HÌNH HỆ THỐNG", level=2)
p3 = doc.add_heading("4.1.1. Cấu hình môi trường Node.js và Hardhat", level=3)

# Check style name
print("Heading 1 style:", p1.style.name)
print("Heading 2 style:", p2.style.name)
print("Heading 3 style:", p3.style.name)
