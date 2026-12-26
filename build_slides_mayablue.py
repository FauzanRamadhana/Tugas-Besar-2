"""
Generator PPTX Bergaya Maya Blue Bento (selaras dengan Web UI Demo & presentasi_demo.html).
Menghasilkan file Presentasi_MayaBlue.pptx (10 slide 16:9, dapat diedit penuh di PowerPoint).
"""

from __future__ import annotations

import os
from typing import List, Tuple

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

BG_PAGE = RGBColor(242, 247, 253)       # #F2F7FD
BG_CARD = RGBColor(255, 255, 255)       # #FFFFFF
BG_TILE = RGBColor(244, 248, 254)       # #F4F8FE
BORDER_SOFT = RGBColor(227, 237, 249)   # #E3EDF9
MAYA_BLUE = RGBColor(139, 188, 248)     # #8BBCF8
MAYA_STRONG = RGBColor(85, 150, 240)    # #5596F0
MAYA_TINT = RGBColor(232, 242, 254)     # #E8F2FE
INK = RGBColor(23, 29, 41)              # #171D29
MUTED = RGBColor(104, 117, 138)         # #68758A
WHITE = RGBColor(255, 255, 255)

FONT_SANS = "Segoe UI"
FONT_MONO = "Consolas"


def no_shadow(shape) -> None:
    shape.shadow.inherit = False


def set_bg(slide) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = BG_PAGE


def add_rounded_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    fill_color: RGBColor = BG_CARD,
    border_color: RGBColor | None = BORDER_SOFT,
    radius: float = 0.08,
):
    card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(height),
    )
    card.adjustments[0] = radius
    card.fill.solid()
    card.fill.fore_color.rgb = fill_color
    if border_color is not None:
        card.line.color.rgb = border_color
        card.line.width = Pt(1)
    else:
        card.line.fill.background()
    no_shadow(card)
    return card


def add_text(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str,
    size: float = 12,
    bold: bool = False,
    color: RGBColor = INK,
    font: str = FONT_SANS,
    align=PP_ALIGN.LEFT,
):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = align
    p.text = text
    p.font.name = font
    p.font.size = Pt(size)
    p.font.bold = bold
    p.font.color.rgb = color
    return tb


def add_header(slide, title: str, tag: str, page_num: int) -> None:
    add_text(slide, 0.55, 0.36, 9.2, 0.45, title, size=22, bold=True, color=INK)

    pill = add_rounded_card(slide, 10.1, 0.38, 2.68, 0.36, fill_color=MAYA_TINT, border_color=None, radius=0.45)
    tf = pill.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    p.text = tag
    p.font.name = FONT_SANS
    p.font.size = Pt(10.5)
    p.font.bold = True
    p.font.color.rgb = MAYA_STRONG

    add_text(slide, 0.55, 7.05, 8.0, 0.25, "Tugas Besar 2 - Pengolahan Citra Digital", size=9.5, color=MUTED)
    add_text(slide, 11.5, 7.05, 1.28, 0.25, f"{page_num:02d} / 10", size=9.5, bold=True, color=MUTED, align=PP_ALIGN.RIGHT)


def add_image_fit(slide, img_path: str, left: float, top: float, width: float, height: float) -> None:
    if not os.path.isfile(img_path):
        return
    with Image.open(img_path) as im:
        iw, ih = im.size
    box_ratio = width / height
    img_ratio = iw / ih
    if img_ratio > box_ratio:
        w = width
        h = width / img_ratio
        x = left
        y = top + (height - h) / 2.0
    else:
        h = height
        w = height * img_ratio
        x = left + (width - w) / 2.0
        y = top
    slide.shapes.add_picture(img_path, Inches(x), Inches(y), width=Inches(w), height=Inches(h))


def add_tile_items(slide, left: float, top: float, width: float, items: List[Tuple[str, str]], tile_h: float = 0.92, gap: float = 0.14):
    y = top
    for head, desc in items:
        add_rounded_card(slide, left, y, width, tile_h, fill_color=BG_TILE, border_color=None, radius=0.14)
        add_text(slide, left + 0.16, y + 0.10, width - 0.32, 0.24, head, size=11.5, bold=True, color=INK)
        add_text(slide, left + 0.16, y + 0.36, width - 0.32, tile_h - 0.42, desc, size=10.5, color=MUTED)
        y += tile_h + gap


def add_table(slide, left: float, top: float, width: float, col_widths: List[float], headers: List[str], rows: List[List[str]], font_size: float = 9.5, row_h: float = 0.34):
    n_rows = len(rows) + 1
    n_cols = len(headers)
    shape = slide.shapes.add_table(n_rows, n_cols, Inches(left), Inches(top), Inches(width), Inches(n_rows * row_h))
    tbl = shape.table
    for i, w in enumerate(col_widths):
        tbl.columns[i].width = Inches(w)
    for c, h_text in enumerate(headers):
        cell = tbl.cell(0, c)
        cell.fill.solid()
        cell.fill.fore_color.rgb = BG_TILE
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.text = h_text
        p.font.name = FONT_SANS
        p.font.size = Pt(font_size)
        p.font.bold = True
        p.font.color.rgb = MUTED
    for r_idx, row in enumerate(rows, start=1):
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = BG_CARD
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = FONT_MONO if c_idx > 0 and ("=" in val or "-" in val or val.isdigit()) else FONT_SANS
            p.font.size = Pt(font_size)
            p.font.color.rgb = INK


def build() -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # SLIDE 1: COVER
    s1 = prs.slides.add_slide(blank)
    set_bg(s1)
    add_rounded_card(s1, 0.55, 0.55, 7.6, 6.4, fill_color=MAYA_BLUE, border_color=None, radius=0.06)
    add_text(s1, 1.05, 1.25, 6.6, 1.8, "Deteksi Bentuk &\nObjek Dunia Nyata", size=38, bold=True, color=WHITE)
    add_text(
        s1, 1.05, 3.2, 6.4, 1.2,
        "Tugas Besar 2 Pengolahan Citra Digital (Tahap 1 & Tahap 2) menggunakan pendekatan pengolahan citra klasik tanpa Machine Learning.",
        size=15, color=WHITE,
    )
    add_rounded_card(s1, 1.05, 5.4, 2.8, 1.0, fill_color=MAYA_STRONG, border_color=None, radius=0.18)
    add_text(s1, 1.25, 5.55, 2.4, 0.4, "100%", size=20, bold=True, color=WHITE)
    add_text(s1, 1.25, 5.98, 2.4, 0.3, "Tahap 1 (48/48 objek)", size=10.5, color=WHITE)

    add_rounded_card(s1, 4.1, 5.4, 2.8, 1.0, fill_color=MAYA_STRONG, border_color=None, radius=0.18)
    add_text(s1, 4.3, 5.55, 2.4, 0.4, "100%", size=20, bold=True, color=WHITE)
    add_text(s1, 4.3, 5.98, 2.4, 0.3, "Tahap 2 (33/33 objek)", size=10.5, color=WHITE)

    add_rounded_card(s1, 8.4, 0.55, 4.38, 3.05, fill_color=BG_CARD, radius=0.08)
    add_image_fit(s1, "logo_telkom.png", 9.4, 0.85, 2.4, 1.7)
    add_text(s1, 8.6, 2.75, 3.98, 0.35, "UNIVERSITAS TELKOM", size=14, bold=True, color=INK, align=PP_ALIGN.CENTER)
    add_text(s1, 8.6, 3.12, 3.98, 0.28, "Semester 3 - 2026", size=11, color=MUTED, align=PP_ALIGN.CENTER)

    add_rounded_card(s1, 8.4, 3.85, 4.38, 3.1, fill_color=BG_CARD, radius=0.08)
    add_text(s1, 8.7, 4.1, 3.8, 0.35, "Anggota Kelompok", size=14, bold=True, color=INK)
    members = [
        ("Achmad Dani Saputra", "103012580004"),
        ("Fauzan Ramadhana Sadikin", "103012580025"),
        ("Balbino Pedro Baptista", "103012350551"),
    ]
    my = 4.6
    for name, nim in members:
        add_rounded_card(s1, 8.68, my, 3.82, 0.62, fill_color=BG_TILE, border_color=None, radius=0.2)
        add_text(s1, 8.85, my + 0.08, 3.5, 0.24, name, size=11, bold=True, color=INK)
        add_text(s1, 8.85, my + 0.33, 3.5, 0.22, nim, size=9.5, color=MUTED, font=FONT_MONO)
        my += 0.74

    # SLIDE 2: RUANG LINGKUP
    s2 = prs.slides.add_slide(blank)
    set_bg(s2)
    add_header(s2, "Evolusi Tahap 1 ke Tahap 2", "Ruang Lingkup", 2)
    add_rounded_card(s2, 0.55, 1.05, 5.95, 5.75)
    add_text(s2, 0.85, 1.32, 5.3, 0.35, "Tahap 1: Citra Sintetik Biner", size=15, bold=True)
    add_tile_items(s2, 0.85, 1.85, 5.35, [
        ("Input", "Citra biner hitam-putih (bg=0, fg=255) format PNG, JPG, BMP."),
        ("5 Kelas Bentuk", "Lingkaran, segitiga, kotak, bintang, dan segienam."),
        ("Metode Klasik", "Ekstraksi kontur RETR_EXTERNAL dan deskriptor geometri."),
        ("Hasil Pengujian", "6/6 citra uji mandiri tepat (48/48 objek = 100%)."),
    ], tile_h=1.02, gap=0.16)

    add_rounded_card(s2, 6.83, 1.05, 5.95, 5.75)
    add_text(s2, 7.13, 1.32, 5.3, 0.35, "Tahap 2: Citra Dunia Nyata (ATK)", size=15, bold=True)
    add_tile_items(s2, 7.13, 1.85, 5.35, [
        ("Input", "25 foto asli kamera ponsel di atas kertas HVS putih."),
        ("5 Kelas ATK", "Pulpen, penghapus, tipex, gunting, dan lakban hitam."),
        ("Metode Klasik", "Normalisasi cahaya, Otsu + HSV, morfologi 5x5, dan RETR_CCOMP."),
        ("Hasil Pengujian", "10/10 citra testing tepat (33/33 objek = 100%)."),
    ], tile_h=1.02, gap=0.16)

    # SLIDE 3: TAHAP 1 METODE
    s3 = prs.slides.add_slide(blank)
    set_bg(s3)
    add_header(s3, "Metode Ekstraksi & Klasifikasi Tahap 1", "Tahap 1", 3)
    add_rounded_card(s3, 0.55, 1.05, 5.95, 5.75)
    add_text(s3, 0.85, 1.32, 5.3, 0.35, "Deskriptor Geometri (shape_detector.py)", size=15, bold=True)
    add_tile_items(s3, 0.85, 1.85, 5.35, [
        ("Aproksimasi Poligon (2 Tingkat)", "Douglas-Peucker 0.02P (coarse) dan 0.012P (fine)."),
        ("Kebulatan & Soliditas", "Circularity = 4piA/P^2, Solidity = A/Hull, dan convexityDefects."),
        ("Invarian Rotasi", "minAreaRect untuk Aspect Ratio dan Rectangularity."),
        ("Rasio Enclosing", "minEnclosingCircle dan minEnclosingTriangle."),
    ], tile_h=1.02, gap=0.16)

    add_rounded_card(s3, 6.83, 1.05, 5.95, 5.75)
    add_text(s3, 7.13, 1.32, 5.3, 0.35, "Urutan Aturan Klasifikasi", size=15, bold=True)
    add_tile_items(s3, 7.13, 1.85, 5.35, [
        ("1. Bintang", "Solidity < 0.82 atau >= 4 lekukan konveks signifikan."),
        ("2. Segitiga", "Vertices = 3 atau triangle_fill >= 0.88."),
        ("3. Kotak", "Vertices = 4 dengan Rectangularity >= 0.78."),
        ("4. Segienam", "Vertices = 6 (dicek sebelum lingkaran)."),
        ("5. Lingkaran", "Circularity >= 0.80, circle_fill >= 0.87, AR <= 1.25."),
    ], tile_h=0.80, gap=0.14)

    # SLIDE 4: TAHAP 1 EVALUASI
    s4 = prs.slides.add_slide(blank)
    set_bg(s4)
    add_header(s4, "Hasil Uji Dataset Sintetik Tahap 1", "Tahap 1 - 48/48", 4)
    add_rounded_card(s4, 0.55, 1.02, 12.23, 2.75)
    add_table(
        s4, 0.8, 1.20, 11.73, [3.6, 6.9, 1.23],
        ["Berkas Uji", "Output Standar Terminal", "Status"],
        [
            ["uji_1_kombinasi_dasar.png", "lingkaran=1; segitiga=3; kotak=2; bintang=1; segienam=0", "PASS"],
            ["uji_2_lengkap_rotasi.png", "lingkaran=2; segitiga=1; kotak=2; bintang=2; segienam=2", "PASS"],
            ["uji_3_segienam_vs_lingkaran.png", "lingkaran=3; segitiga=0; kotak=0; bintang=0; segienam=3", "PASS"],
            ["uji_4_format_bmp.bmp", "lingkaran=1; segitiga=2; kotak=2; bintang=2; segienam=1", "PASS"],
            ["uji_5_kompresi_jpg.jpg", "lingkaran=2; segitiga=1; kotak=1; bintang=1; segienam=1", "PASS"],
            ["uji_6_padat_12_objek.png", "lingkaran=2; segitiga=3; kotak=2; bintang=2; segienam=3", "PASS"],
        ],
        font_size=9.0, row_h=0.33,
    )
    add_rounded_card(s4, 0.55, 3.98, 5.95, 2.85)
    add_image_fit(s4, "outputs/uji_2_lengkap_rotasi_hasil.png", 0.75, 4.12, 5.55, 2.25)
    add_text(s4, 0.75, 6.45, 5.55, 0.25, "Output overlay uji_2_lengkap_rotasi.png (9 objek)", size=10, color=MUTED)

    add_rounded_card(s4, 6.83, 3.98, 5.95, 2.85)
    add_image_fit(s4, "outputs/uji_6_padat_12_objek_hasil.png", 7.03, 4.12, 5.55, 2.25)
    add_text(s4, 7.03, 6.45, 5.55, 0.25, "Output overlay uji_6_padat_12_objek.png (12 objek)", size=10, color=MUTED)

    # SLIDE 5: TAHAP 2 DOMAIN
    s5 = prs.slides.add_slide(blank)
    set_bg(s5)
    add_header(s5, "Domain Alat Tulis Kantor & 5 Kelas Objek", "Tahap 2 - 25 Foto", 5)
    stats = [
        ("Foto Kalibrasi", "15 citra", "3 foto per kelas objek"),
        ("Foto Testing", "10 citra", "Kombinasi 2-5 objek (33 objek)"),
        ("Kondisi Foto", "Variatif", "Rotasi bebas, jarak, redup & bayangan"),
    ]
    for i, (lbl, num, sub) in enumerate(stats):
        x = 0.55 + i * 4.18
        add_rounded_card(s5, x, 1.05, 3.87, 1.35)
        add_text(s5, x + 0.22, 1.18, 3.4, 0.24, lbl, size=10, color=MUTED)
        add_text(s5, x + 0.22, 1.44, 3.4, 0.45, num, size=22, bold=True)
        add_text(s5, x + 0.22, 1.96, 3.4, 0.25, sub, size=10, color=MUTED)

    classes_info = [
        ("Pulpen", "Silinder ramping memanjang tanpa lubang.", "AR 9.8-16.3\nHoles: 0"),
        ("Penghapus", "Balok persegi panjang padat mengisi bbox.", "Rect 0.88-0.93\nSol 0.97-0.98"),
        ("Tipe-X", "Kapsul oval padat berujung tumpul.", "AR 1.56-2.02\nRect 0.68-0.69"),
        ("Gunting", "Non-konveks dengan 2 lubang pegangan.", "Holes: 2\nSol 0.42-0.53"),
        ("Lakban", "Cincin bulat simetris dengan 1 lubang.", "Holes: 1\nCirc 0.82-0.84"),
    ]
    for i, (cname, desc, feat) in enumerate(classes_info):
        x = 0.55 + i * 2.49
        add_rounded_card(s5, x, 2.65, 2.27, 4.15)
        add_text(s5, x + 0.18, 2.9, 1.9, 0.35, cname, size=15, bold=True)
        add_text(s5, x + 0.18, 3.35, 1.9, 1.4, desc, size=11, color=MUTED)
        add_rounded_card(s5, x + 0.18, 5.55, 1.9, 0.95, fill_color=BG_TILE, border_color=None, radius=0.16)
        add_text(s5, x + 0.28, 5.72, 1.7, 0.65, feat, size=10, font=FONT_MONO, color=INK)

    # SLIDE 6: TAHAP 2 PIPELINE
    s6 = prs.slides.add_slide(blank)
    set_bg(s6)
    add_header(s6, "Arsitektur Pipeline Pengolahan Citra", "Tahap 2 - Pipeline", 6)
    steps = [
        ("1", "Normalisasi Pencahayaan", "Resize maks 1000 px, grayscale, lalu bagi dengan estimasi latar Gaussian blur skala besar (cv2.divide).", "Meredam cahaya tidak merata dan bayangan tipis."),
        ("2", "Segmentasi Otsu + HSV", "Menggabungkan THRESH_BINARY_INV + OTSU dengan kanal saturasi HSV (S > 45).", "Objek gelap dan berwarna terang tersegmentasi utuh."),
        ("3", "Morfologi Biner", "Closing 2x dan Opening 1x menggunakan kernel elips 5 x 5.", "Menutup celah kilap tanpa menutup lubang objek."),
        ("4", "Ekstraksi & Klasifikasi", "Ekstraksi RETR_CCOMP untuk menghitung lubang (Euler Number) dan fitur geometri.", "Klasifikasi rule-based murni tanpa ML/DL."),
    ]
    for i, (num, title, desc, note) in enumerate(steps):
        x = 0.55 + i * 3.12
        add_rounded_card(s6, x, 1.10, 2.88, 5.65)
        badge = add_rounded_card(s6, x + 0.22, 1.38, 0.45, 0.45, fill_color=MAYA_BLUE, border_color=None, radius=0.25)
        p = badge.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        p.text = num
        p.font.name = FONT_SANS
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = WHITE
        add_text(s6, x + 0.22, 2.0, 2.44, 0.55, title, size=14, bold=True)
        add_text(s6, x + 0.22, 2.65, 2.44, 2.2, desc, size=11.5, color=INK)
        add_rounded_card(s6, x + 0.22, 5.3, 2.44, 1.15, fill_color=BG_TILE, border_color=None, radius=0.14)
        add_text(s6, x + 0.34, 5.45, 2.2, 0.85, note, size=10, color=MUTED)

    # SLIDE 7: VISUALISASI PIPELINE
    s7 = prs.slides.add_slide(blank)
    set_bg(s7)
    add_header(s7, "Visualisasi Bertahap pada Sampel test_09.jpg", "Tahap 2 - 5 Tahap", 7)
    top_imgs = [
        ("tahap2/outputs/pipeline_test_09/test_09_1_asli.png", "1. Citra Asli"),
        ("tahap2/outputs/pipeline_test_09/test_09_2_normalisasi.png", "2. Normalisasi Pencahayaan"),
        ("tahap2/outputs/pipeline_test_09/test_09_3_segmentasi.png", "3. Segmentasi (Otsu + HSV)"),
    ]
    for i, (path, cap) in enumerate(top_imgs):
        x = 0.55 + i * 4.18
        add_rounded_card(s7, x, 1.05, 3.87, 2.75)
        add_image_fit(s7, path, x + 0.14, 1.18, 3.59, 2.15)
        add_text(s7, x + 0.14, 3.42, 3.59, 0.25, cap, size=10.5, bold=True)

    bot_imgs = [
        ("tahap2/outputs/pipeline_test_09/test_09_4_morfologi.png", "4. Morfologi Biner (Kernel 5x5)"),
        ("tahap2/outputs/pipeline_test_09/test_09_5_hasil_akhir.png", "5. Hasil Deteksi Akhir (5/5 Kelas Tepat)"),
    ]
    for i, (path, cap) in enumerate(bot_imgs):
        x = 0.55 + i * 6.28
        add_rounded_card(s7, x, 4.02, 5.95, 2.8)
        add_image_fit(s7, path, x + 0.18, 4.14, 5.59, 2.22)
        add_text(s7, x + 0.18, 6.45, 5.59, 0.25, cap, size=10.5, bold=True)

    # SLIDE 8: KALIBRASI
    s8 = prs.slides.add_slide(blank)
    set_bg(s8)
    add_header(s8, "Profil Kalibrasi Fitur (15 Foto Asli)", "Tahap 2 - Kalibrasi", 8)
    add_rounded_card(s8, 0.55, 1.10, 12.23, 5.65)
    add_table(
        s8, 0.85, 1.40, 11.63, [1.4, 1.45, 1.3, 1.3, 1.45, 0.85, 3.88],
        ["Kelas", "Aspect Ratio", "Circularity", "Solidity", "Rectangularity", "Holes", "Aturan Klasifikasi"],
        [
            ["Gunting", "2.21 - 2.37", "0.15 - 0.23", "0.42 - 0.53", "0.31 - 0.40", "2", "Holes>=2, AR>=1.5, Sol<0.75"],
            ["Lakban", "1.21 - 1.23", "0.82 - 0.84", "0.49 - 0.52", "0.78 - 0.79", "1", "Holes=1, Circ>=0.60, AR<=1.50"],
            ["Pulpen", "9.82 - 16.32", "0.14 - 0.23", "0.89 - 0.94", "0.77 - 0.84", "0", "AR>=7.0, Ecc>=0.96"],
            ["Penghapus", "2.22 - 5.11", "0.42 - 0.64", "0.97 - 0.98", "0.88 - 0.93", "0", "Holes=0, Rect>=0.80, Sol>=0.93"],
            ["Tipe-X", "1.56 - 2.02", "0.62 - 0.67", "0.95 - 0.96", "0.68 - 0.69", "0", "Holes=0, AR<3.5, Rect<0.80"],
        ],
        font_size=10.5, row_h=0.55,
    )
    add_rounded_card(s8, 0.85, 5.35, 11.63, 1.05, fill_color=BG_TILE, border_color=None, radius=0.16)
    add_text(s8, 1.1, 5.50, 11.1, 0.28, "Separabilitas Antar-Kelas", size=12, bold=True)
    add_text(
        s8, 1.1, 5.82, 11.1, 0.45,
        "Topologi lubang langsung memisahkan gunting (2) dan lakban (1) dari 3 objek padat (0). Aspect Ratio memisahkan pulpen (>= 9.8), sedangkan Rectangularity memisahkan penghapus (>= 0.88) dari tipex (<= 0.69).",
        size=10.5, color=MUTED,
    )

    # SLIDE 9: EVALUASI TESTING
    s9 = prs.slides.add_slide(blank)
    set_bg(s9)
    add_header(s9, "Evaluasi 10 Citra Testing Dunia Nyata", "Tahap 2 - 100%", 9)
    sample_imgs = [
        ("tahap2/outputs/testing/test_04_hasil.png", "test_04.jpg (Bayangan tipis - 3/3)"),
        ("tahap2/outputs/testing/test_06_hasil.png", "test_06.jpg (Agak redup - 3/3)"),
        ("tahap2/outputs/testing/test_10_hasil.png", "test_10.jpg (5 objek rotasi acak - 5/5)"),
    ]
    for i, (path, cap) in enumerate(sample_imgs):
        x = 0.55 + i * 4.18
        add_rounded_card(s9, x, 1.05, 3.87, 2.65)
        add_image_fit(s9, path, x + 0.14, 1.18, 3.59, 2.05)
        add_text(s9, x + 0.14, 3.32, 3.59, 0.25, cap, size=10, bold=True)

    add_rounded_card(s9, 0.55, 3.92, 12.23, 2.90)
    add_table(
        s9, 0.80, 4.12, 11.73, [1.2, 4.65, 1.2, 4.68],
        ["Citra", "Output Deteksi", "Citra", "Output Deteksi"],
        [
            ["test_01", "pulpen=1; penghapus=1 (PASS)", "test_06", "pulpen=1; tipex=1; gunting=1 (PASS)"],
            ["test_02", "tipex=1; lakban=1 (PASS)", "test_07", "pulpen=1; penghapus=1; tipex=1; lakban=1 (PASS)"],
            ["test_03", "pulpen=1; gunting=1 (PASS)", "test_08", "penghapus=1; tipex=1; gunting=1; lakban=1 (PASS)"],
            ["test_04", "penghapus=1; tipex=1; lakban=1 (PASS)", "test_09", "pulpen=1; penghapus=1; tipex=1; gunting=1; lakban=1 (PASS)"],
            ["test_05", "penghapus=1; gunting=1; lakban=1 (PASS)", "test_10", "pulpen=1; penghapus=1; tipex=1; gunting=1; lakban=1 (PASS)"],
        ],
        font_size=9.0, row_h=0.39,
    )

    # SLIDE 10: ANALISIS & DEMO
    s10 = prs.slides.add_slide(blank)
    set_bg(s10)
    add_header(s10, "Analisis Kegagalan & Demo Web Interaktif", "Eksperimen & Demo", 10)
    add_rounded_card(s10, 0.55, 1.08, 5.95, 5.70)
    add_text(s10, 0.85, 1.32, 5.35, 0.35, "Eksperimen Ukuran Kernel (test_09.jpg)", size=14, bold=True)
    add_table(
        s10, 0.85, 1.78, 5.35, [1.1, 1.15, 3.1],
        ["Kernel", "Objek", "Hasil Deteksi"],
        [
            ["5 x 5", "5/5", "Optimal, lubang terjaga"],
            ["15 x 15", "6 (Salah)", "Muncul 1 kontur semu tipex"],
            ["25 x 25", "Salah", "Lubang gunting & lakban tertutup"],
        ],
        font_size=9.5, row_h=0.45,
    )
    add_tile_items(s10, 0.85, 3.85, 5.35, [
        ("Bayangan Pekat", "Bayangan tangan yang menempel dapat menyatu dengan objek saat Otsu thresholding."),
        ("Kilap Logam & Transparan", "Pantulan cahaya kuat pada bilah logam dapat memecah kontur gunting."),
    ], tile_h=1.22, gap=0.16)

    add_rounded_card(s10, 6.83, 1.08, 5.95, 5.70, fill_color=MAYA_BLUE, border_color=None, radius=0.06)
    add_text(s10, 7.20, 1.40, 5.2, 0.45, "Demo Live: ATK Detector Web", size=20, bold=True, color=WHITE)
    add_text(s10, 7.20, 1.92, 5.2, 0.65, "Antarmuka web lokal (Flask) untuk menguji deteksi dan 5 tahap pipeline secara langsung di browser.", size=12, color=WHITE)

    demo_steps = [
        ("1. Pilih Dataset Uji atau Upload Foto", "Pratinjau citra tampil lebih dulu sebelum deteksi dijalankan."),
        ("2. Uji Variasi Kernel (5x5 / 15x15 / 25x25)", "Bandingkan langsung efek morfologi pada setiap tahap."),
        ("3. Evaluasi Batch 10 Citra & Kalibrasi", "Jalankan: python tahap2/web_app.py (127.0.0.1:5000)"),
    ]
    dy = 2.75
    for h_txt, b_txt in demo_steps:
        add_rounded_card(s10, 7.20, dy, 5.2, 0.92, fill_color=MAYA_STRONG, border_color=None, radius=0.16)
        add_text(s10, 7.40, dy + 0.12, 4.8, 0.26, h_txt, size=11.5, bold=True, color=WHITE)
        add_text(s10, 7.40, dy + 0.44, 4.8, 0.36, b_txt, size=10, color=WHITE)
        dy += 1.06

    add_text(s10, 7.20, 6.15, 5.2, 0.35, "Terima Kasih - Sesi Demo & Tanya Jawab", size=13, bold=True, color=WHITE)

    out_path = "Presentasi_MayaBlue.pptx"
    prs.save(out_path)
    print(f"Berhasil membuat: {out_path} ({len(prs.slides)} slide)")


if __name__ == "__main__":
    build()
