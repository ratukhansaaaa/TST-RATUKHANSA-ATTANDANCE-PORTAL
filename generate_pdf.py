#!/usr/bin/env python3
"""
Generate README.pdf from README.md with professional styling
"""

import re
from pathlib import Path
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY, TA_RIGHT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak, 
    Table, TableStyle, Image, PageTemplate, Frame, KeepTogether
)
from reportlab.lib import colors
from reportlab.pdfgen import canvas

# Read the README.md file
readme_path = Path("README.md")
with open(readme_path, "r", encoding="utf-8") as f:
    content = f.read()

# Create PDF document
pdf_path = Path("README.pdf")
doc = SimpleDocTemplate(
    str(pdf_path),
    pagesize=A4,
    rightMargin=0.75*inch,
    leftMargin=0.75*inch,
    topMargin=0.75*inch,
    bottomMargin=0.75*inch,
    title="TST Attendance Portal - Documentation",
    author="Ratu Team",
)

# Create styles
styles = getSampleStyleSheet()

# Custom styles
title_style = ParagraphStyle(
    'CustomTitle',
    parent=styles['Heading1'],
    fontSize=24,
    textColor=colors.HexColor('#0052cc'),
    spaceAfter=30,
    alignment=TA_CENTER,
    fontName='Helvetica-Bold'
)

heading1_style = ParagraphStyle(
    'CustomHeading1',
    parent=styles['Heading1'],
    fontSize=16,
    textColor=colors.HexColor('#0052cc'),
    spaceAfter=12,
    spaceBefore=12,
    fontName='Helvetica-Bold'
)

heading2_style = ParagraphStyle(
    'CustomHeading2',
    parent=styles['Heading2'],
    fontSize=13,
    textColor=colors.HexColor('#003d99'),
    spaceAfter=10,
    spaceBefore=10,
    fontName='Helvetica-Bold'
)

heading3_style = ParagraphStyle(
    'CustomHeading3',
    parent=styles['Heading3'],
    fontSize=11,
    textColor=colors.HexColor('#1a73e8'),
    spaceAfter=8,
    spaceBefore=8,
    fontName='Helvetica-Bold'
)

body_style = ParagraphStyle(
    'CustomBody',
    parent=styles['BodyText'],
    fontSize=10,
    alignment=TA_JUSTIFY,
    spaceAfter=10,
    leading=14,
)

code_style = ParagraphStyle(
    'CustomCode',
    parent=styles['BodyText'],
    fontSize=9,
    fontName='Courier',
    textColor=colors.HexColor('#262626'),
    backColor=colors.HexColor('#f5f5f5'),
    leftIndent=20,
    spaceAfter=10,
    leading=11,
)

list_style = ParagraphStyle(
    'CustomList',
    parent=styles['BodyText'],
    fontSize=10,
    spaceAfter=6,
    leftIndent=20,
    leading=12,
)

# Parse markdown and create story
story = []

# Add title page
story.append(Spacer(1, 1.5*inch))
story.append(Paragraph("TST Attendance Portal", title_style))
story.append(Paragraph("(Ratu)", styles['Normal']))
story.append(Spacer(1, 0.3*inch))
story.append(Paragraph("Documentation & System Guide", styles['Normal']))
story.append(Spacer(1, 0.2*inch))
story.append(Paragraph("Version 1.0.0", ParagraphStyle(
    'subtitle',
    parent=styles['Normal'],
    fontSize=11,
    textColor=colors.HexColor('#595959'),
    alignment=TA_CENTER
)))
story.append(Spacer(1, 1*inch))
story.append(Paragraph(f"January 8, 2026", ParagraphStyle(
    'date',
    parent=styles['Normal'],
    fontSize=10,
    textColor=colors.HexColor('#8c8c8c'),
    alignment=TA_CENTER
)))
story.append(PageBreak())

# Parse content line by line
lines = content.split('\n')
i = 0
while i < len(lines):
    line = lines[i].rstrip()
    
    # Skip empty lines at start of sections
    if not line:
        story.append(Spacer(1, 0.1*inch))
        i += 1
        continue
    
    # Parse headers
    if line.startswith('# '):
        heading = line[2:].strip()
        story.append(Paragraph(heading, heading1_style))
        i += 1
    elif line.startswith('## '):
        heading = line[3:].strip()
        story.append(Paragraph(heading, heading2_style))
        i += 1
    elif line.startswith('### '):
        heading = line[4:].strip()
        story.append(Paragraph(heading, heading3_style))
        i += 1
    
    # Parse code blocks
    elif line.startswith('```'):
        code_lines = []
        i += 1
        while i < len(lines) and not lines[i].startswith('```'):
            code_lines.append(lines[i])
            i += 1
        code_text = '\n'.join(code_lines).strip()
        # Clean up code formatting
        code_text = code_text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        story.append(Paragraph(f"<font face=\"Courier\" size=\"9\">{code_text}</font>", code_style))
        story.append(Spacer(1, 0.1*inch))
        i += 1  # Skip closing ```
    
    # Parse lists
    elif line.startswith('- '):
        bullet = line[2:].strip()
        story.append(Paragraph(f"• {bullet}", list_style))
        i += 1
    elif line.startswith('  - '):
        bullet = line[4:].strip()
        story.append(Paragraph(f"  ◦ {bullet}", list_style))
        i += 1
    
    # Parse bold text
    elif line.startswith('**') and line.endswith('**'):
        text = line[2:-2].strip()
        story.append(Paragraph(f"<b>{text}</b>", heading3_style))
        i += 1
    
    # Parse horizontal lines
    elif line.startswith('---'):
        story.append(Spacer(1, 0.1*inch))
        story.append(Paragraph("_" * 80, ParagraphStyle(
            'hr',
            parent=styles['Normal'],
            textColor=colors.HexColor('#d9d9d9'),
            fontSize=8
        )))
        story.append(Spacer(1, 0.1*inch))
        i += 1
    
    # Parse regular paragraphs
    elif line.strip():
        text = line.strip()
        
        # Fix markdown bold formatting - convert ** to proper HTML bold
        import re
        text = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', text)
        # Fix markdown code - convert ` to courier font
        text = re.sub(r'`([^`]+)`', r'<font face="Courier" size="9">\1</font>', text)
        
        story.append(Paragraph(text, body_style))
        i += 1
    else:
        i += 1

# Add table of contents at the end
story.append(PageBreak())
story.append(Paragraph("Document Information", heading1_style))
story.append(Spacer(1, 0.2*inch))
story.append(Paragraph("<b>Generated:</b> January 8, 2026", body_style))
story.append(Paragraph("<b>Version:</b> 1.0.0", body_style))
story.append(Paragraph("<b>Project:</b> TST Attendance Portal (Ratu)", body_style))
story.append(Paragraph("<b>Repository:</b> https://github.com/ratukhansaaaa/tst-ratu-attendance-portal", body_style))
story.append(Spacer(1, 0.2*inch))
story.append(Paragraph("<b>Contents:</b>", heading2_style))
toc_items = [
    "1. Pengenalan Sistem",
    "2. Fitur Utama",
    "3. Arsitektur Sistem",
    "4. Cara Akses",
    "5. Instalasi & Setup",
    "6. Panduan Penggunaan",
    "7. API Documentation",
    "8. Troubleshooting",
    "9. Development Notes",
    "10. Tech Stack",
    "11. Security & Performance",
    "12. Maintenance",
]
for item in toc_items:
    story.append(Paragraph(item, list_style))

# Build PDF
try:
    doc.build(story)
    print(f"✅ PDF generated successfully: {pdf_path.absolute()}")
    print(f"📄 File size: {pdf_path.stat().st_size / 1024:.1f} KB")
except Exception as e:
    print(f"❌ Error generating PDF: {e}")
    exit(1)
