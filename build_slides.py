"""
Generator Slide Presentasi Tugas Besar 2 (Tahap 1 & Tahap 2) — Pengolahan Citra Digital.
Desain editorial minimalis (16:9), tanpa drop-shadow berlebih, tipografi rapi,
dan berbasis data serta gambar aktual dari proyek.
"""

from __future__ import annotations

import json
import os
from typing import List, Tuple

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

# Palet editorial akademis
BG_COLOR = RGBColor(250, 250, 250)      # #FAFAFA
SURFACE = RGBColor(255, 255, 255)       # #FFFFFF
INK = RGBColor(17, 24, 39)              # #111827
MUTED = RGBColor(75, 85, 99)            # #4B5563
BORDER = RGBColor(220, 224, 230)        # #DCE0E6
ACCENT = RGBColor(159, 18, 57)          # #9F1239 (Telkom Crimson)
DARK_CODE = RGBColor(24, 24, 27)        # #18181B
TABLE_HDR = RGBColor(243, 244, 246)     # #F3F4F6

FONT_SANS = "Helvetica Neue"
FONT_MONO = "Menlo"


def no_shadow(shape) -> None:
    shape.shadow.inherit = False


def set_bg(slide, color: RGBColor = BG_COLOR) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, kicker: str, title: str, page_num: int) -> None:
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.65), Inches(0.46), Inches(0.38), Inches(0.045))
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT
    bar.line.fill.background()
    no_shadow(bar)

    tb_k = slide.shapes.add_textbox(Inches(1.13), Inches(0.37), Inches(8.0), Inches(0.24))
    tf_k = tb_k.text_frame
    tf_k.margin_left = tf_k.margin_top = tf_k.margin_right = tf_k.margin_bottom = 0
    p_k = tf_k.paragraphs[0]
    p_k.text = kicker.upper()
    p_k.font.name = FONT_SANS
    p_k.font.size = Pt(9.5)
    p_k.font.bold = True
    p_k.font.color.rgb = ACCENT

    tb_t = slide.shapes.add_textbox(Inches(0.65), Inches(0.64), Inches(12.0), Inches(0.5))
    tf_t = tb_t.text_frame
    tf_t.margin_left = tf_t.margin_top = tf_t.margin_right = tf_t.margin_bottom = 0
    p_t = tf_t.paragraphs[0]
    p_t.text = title
    p_t.font.name = FONT_SANS
    p_t.font.size = Pt(23)
    p_t.font.bold = True
    p_t.font.color.rgb = INK

    sep = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.65), Inches(1.20), Inches(12.03), Inches(0.012))
    sep.fill.solid()
    sep.fill.fore_color.rgb = BORDER
    sep.line.fill.background()
    no_shadow(sep)

    # Footer
    tb_f = slide.shapes.add_textbox(Inches(0.65), Inches(7.10), Inches(10.0), Inches(0.22))
    tf_f = tb_f.text_frame
    tf_f.margin_left = tf_f.margin_top = 0
    p_f = tf_f.paragraphs[0]
    p_f.text = "Tugas Besar 2 — Pengolahan Citra Digital  |  Universitas Telkom"
    p_f.font.name = FONT_SANS
    p_f.font.size = Pt(9)
    p_f.font.color.rgb = MUTED

    tb_p = slide.shapes.add_textbox(Inches(11.8), Inches(7.10), Inches(0.88), Inches(0.22))
    tf_p = tb_p.text_frame
    tf_p.margin_right = tf_p.margin_top = 0
    p_p = tf_p.paragraphs[0]
    p_p.alignment = PP_ALIGN.RIGHT
    p_p.text = f"{page_num:02d}"
    p_p.font.name = FONT_MONO
    p_p.font.size = Pt(9)
    p_p.font.color.rgb = MUTED


def add_card(slide, left: float, top: float, width: float, height: float, border_color: RGBColor = BORDER):
    card = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.fill.solid()
    card.fill.fore_color.rgb = SURFACE
    card.line.color.rgb = border_color
    card.line.width = Pt(1)
    no_shadow(card)
    return card


def add_bullets(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    items: List[Tuple[str, str]],
    font_size: int = 12.5,
    space_after: int = 8,
) -> None:
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.28
        if lead:
            r1 = p.add_run()
            r1.text = f"•  {lead}: " if body else f"•  {lead}"
            r1.font.name = FONT_SANS
            r1.font.size = Pt(font_size)
            r1.font.bold = True
            r1.font.color.rgb = INK
        if body:
            r2 = p.add_run()
            r2.text = body if lead else f"•  {body}"
            r2.font.name = FONT_SANS
            r2.font.size = Pt(font_size)
            r2.font.color.rgb = MUTED


def add_table(
    slide,
    left: float,
    top: float,
    width: float,
    col_widths: List[float],
    headers: List[str],
    rows: List[List[str]],
    font_size: float = 10.5,
    row_height: float = 0.44,
    mono_cols: Tuple[int, ...] = (0,),
) -> None:
    total_rows = len(rows) + 1
    shape = slide.shapes.add_table(
        total_rows, len(headers), Inches(left), Inches(top), Inches(width), Inches(row_height * total_rows)
    )
    table = shape.table
    for i, w in enumerate(col_widths):
        table.columns[i].width = Inches(w)

    for c_idx, h_text in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = TABLE_HDR
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = Inches(0.10)
        cell.margin_right = Inches(0.08)
        cell.margin_top = Inches(0.05)
        cell.margin_bottom = Inches(0.05)
        p = cell.text_frame.paragraphs[0]
        p.text = h_text
        p.font.name = FONT_SANS
        p.font.size = Pt(font_size)
        p.font.bold = True
        p.font.color.rgb = INK

    for r_idx, row in enumerate(rows, start=1):
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = SURFACE
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.10)
            cell.margin_right = Inches(0.08)
            cell.margin_top = Inches(0.05)
            cell.margin_bottom = Inches(0.05)
            p = cell.text_frame.paragraphs[0]
            p.text = val
            is_mono = c_idx in mono_cols
            p.font.name = FONT_MONO if is_mono else FONT_SANS
            p.font.size = Pt(font_size - 0.5 if is_mono else font_size)
            p.font.bold = (c_idx == 0)
            p.font.color.rgb = INK if c_idx == 0 else MUTED


def add_code_box(slide, left: float, top: float, width: float, height: float, lines: List[str], font_size: float = 10) -> None:
    box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.fill.solid()
    box.fill.fore_color.rgb = DARK_CODE
    box.line.fill.background()
    no_shadow(box)

    tb = slide.shapes.add_textbox(Inches(left + 0.18), Inches(top + 0.12), Inches(width - 0.36), Inches(height - 0.24))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for idx, line in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.text = line
        p.font.name = FONT_MONO
        p.font.size = Pt(font_size)
        p.font.color.rgb = RGBColor(229, 231, 235)
        p.space_after = Pt(2)


def add_picture_fit(slide, img_path: str, left: float, top: float, max_w: float, max_h: float) -> None:
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = min(max_w / iw, max_h / ih)
    w = iw * ratio
    h = ih * ratio
    x = left + (max_w - w) / 2.0
    y = top + (max_h - h) / 2.0
    slide.shapes.add_picture(img_path, Inches(x), Inches(y), width=Inches(w), height=Inches(h))


def build_presentation(out_path: str = "Presentasi_Tugas_Besar_2_PCD.pptx") -> None:
    with open("tahap2/calibration_profile.json", "r", encoding="utf-8") as f:
        prof = json.load(f)

    def rng(cls: str, key: str, fmt: str = ".2f") -> str:
        s = prof[cls][key]
        return f"{s['min']:{fmt}}–{s['max']:{fmt}}"

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # =========================================================
    # SLIDE 1: COVER
    # =========================================================
    s1 = prs.slides.add_slide(blank)
    set_bg(s1)

    accent_strip = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.85), Inches(1.55), Inches(0.06), Inches(2.25))
    accent_strip.fill.solid()
    accent_strip.fill.fore_color.rgb = ACCENT
    accent_strip.line.fill.background()
    no_shadow(accent_strip)

    if os.path.isfile("logo_telkom.png"):
        add_picture_fit(s1, "logo_telkom.png", 11.15, 0.72, 1.35, 1.35)

    tb_k = s1.shapes.add_textbox(Inches(1.12), Inches(1.52), Inches(9.0), Inches(0.3))
    pk = tb_k.text_frame.paragraphs[0]
    pk.text = "TUGAS BESAR 2  ·  PENGOLAHAN CITRA DIGITAL"
    pk.font.name = FONT_SANS; pk.font.size = Pt(11.5); pk.font.bold = True; pk.font.color.rgb = ACCENT

    tb_title = s1.shapes.add_textbox(Inches(1.12), Inches(1.92), Inches(9.6), Inches(1.35))
    tf_title = tb_title.text_frame; tf_title.word_wrap = True
    pt1 = tf_title.paragraphs[0]
    pt1.text = "Ekstraksi Fitur Geometri & Deteksi Objek Dunia Nyata"
    pt1.font.name = FONT_SANS; pt1.font.size = Pt(34); pt1.font.bold = True; pt1.font.color.rgb = INK

    tb_sub = s1.shapes.add_textbox(Inches(1.12), Inches(3.42), Inches(9.6), Inches(0.45))
    ps = tb_sub.text_frame.paragraphs[0]
    ps.text = "Pendekatan Pengolahan Citra Klasik (Rule-Based) Tanpa Machine Learning / Deep Learning"
    ps.font.name = FONT_SANS; ps.font.size = Pt(15); ps.font.color.rgb = MUTED

    sep1 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.85), Inches(4.55), Inches(11.63), Inches(0.012))
    sep1.fill.solid(); sep1.fill.fore_color.rgb = BORDER; sep1.line.fill.background()
    no_shadow(sep1)

    tb_mem = s1.shapes.add_textbox(Inches(0.85), Inches(4.85), Inches(7.5), Inches(1.35))
    tfm = tb_mem.text_frame
    for idx, line in enumerate([
        "Achmad Dani Saputra  (103012580004)",
        "Fauzan Ramadhana Sadikin  (103012580025)",
        "Balbino Pedro Baptista  (103012350551)",
    ]):
        pm = tfm.paragraphs[0] if idx == 0 else tfm.add_paragraph()
        pm.text = line; pm.font.name = FONT_SANS; pm.font.size = Pt(13.5); pm.font.color.rgb = INK; pm.space_after = Pt(5)

    tb_u = s1.shapes.add_textbox(Inches(9.0), Inches(5.05), Inches(3.48), Inches(0.8))
    pu = tb_u.text_frame.paragraphs[0]; pu.alignment = PP_ALIGN.RIGHT
    pu.text = "Universitas Telkom\n2026"
    pu.font.name = FONT_SANS; pu.font.size = Pt(13.5); pu.font.bold = True; pu.font.color.rgb = MUTED

    # =========================================================
    # SLIDE 2: PERBANDINGAN TAHAP 1 vs TAHAP 2
    # =========================================================
    s2 = prs.slides.add_slide(blank)
    set_bg(s2)
    add_header(s2, "Ruang Lingkup", "Perkembangan dari Citra Sintetik (Tahap 1) ke Dunia Nyata (Tahap 2)", 2)

    add_card(s2, 0.65, 1.50, 5.82, 4.15)
    add_card(s2, 6.86, 1.50, 5.82, 4.15)

    t_c1 = s2.shapes.add_textbox(Inches(0.95), Inches(1.75), Inches(5.2), Inches(0.38))
    p = t_c1.text_frame.paragraphs[0]
    p.text = "Tahap 1 — Citra Biner Sintetik"
    p.font.name = FONT_SANS; p.font.size = Pt(16); p.font.bold = True; p.font.color.rgb = ACCENT

    add_bullets(s2, 0.95, 2.30, 5.2, 3.1, [
        ("Masukan", "Citra biner bersih (latar 0, objek 255) format .png, .jpg, .bmp."),
        ("5 Kelas", "lingkaran, segitiga, kotak, bintang, segienam."),
        ("Kontur", "cv2.findContours mode RETR_EXTERNAL (tanpa lubang)."),
        ("Dataset", "6 citra sintetik (48 objek) buatan skrip."),
    ], font_size=13, space_after=11)

    t_c2 = s2.shapes.add_textbox(Inches(7.16), Inches(1.75), Inches(5.2), Inches(0.38))
    p = t_c2.text_frame.paragraphs[0]
    p.text = "Tahap 2 — Citra Dunia Nyata (ATK)"
    p.font.name = FONT_SANS; p.font.size = Pt(16); p.font.bold = True; p.font.color.rgb = ACCENT

    add_bullets(s2, 7.16, 2.30, 5.2, 3.1, [
        ("Masukan", "Foto kamera RGB di atas kertas HVS putih (pencahayaan tidak merata & bayangan tipis)."),
        ("5 Kelas", "pulpen, penghapus, tipex, gunting, lakban."),
        ("Kontur", "Mode RETR_CCOMP untuk menghitung lubang (Euler Number)."),
        ("Dataset", "25 foto asli kamera ponsel (15 kalibrasi + 10 testing)."),
    ], font_size=13, space_after=11)

    add_card(s2, 0.65, 5.90, 12.03, 0.88, border_color=ACCENT)
    tb_rule = s2.shapes.add_textbox(Inches(0.95), Inches(6.08), Inches(11.4), Inches(0.55))
    tf_r = tb_rule.text_frame; tf_r.word_wrap = True
    pr = tf_r.paragraphs[0]
    r1 = pr.add_run(); r1.text = "Aturan Mutlak: "; r1.font.name = FONT_SANS; r1.font.size = Pt(12.5); r1.font.bold = True; r1.font.color.rgb = ACCENT
    r2 = pr.add_run(); r2.text = "Dilarang menggunakan Machine Learning / Deep Learning (CNN, YOLO, SVM, KNN, Random Forest). Seluruh klasifikasi menggunakan fitur geometri, topologi, dan morfologi klasik (rule-based)."; r2.font.name = FONT_SANS; r2.font.size = Pt(12.5); r2.font.color.rgb = INK

    # =========================================================
    # SLIDE 3: TAHAP 1 — METODE & JEBAKAN SEGIENAM VS LINGKARAN
    # =========================================================
    s3 = prs.slides.add_slide(blank)
    set_bg(s3)
    add_header(s3, "Tahap 1 · Metode", "Ekstraksi Fitur Kontur & Pembeda Segienam vs Lingkaran", 3)

    add_table(
        s3, 0.65, 1.50, 6.45,
        [1.30, 2.55, 2.60],
        ["Kelas", "Aturan Utama", "Deskriptor Kunci"],
        [
            ["bintang", "solidity < 0.82", "Non-konveks, 5 cekungan dalam"],
            ["segitiga", "v_coarse == 3 / t_fill ≥ 0.88", "3 sudut & minEnclosingTriangle"],
            ["kotak", "v_coarse == 4 & rect ≥ 0.78", "4 sudut + rotated bounding box"],
            ["segienam", "v_coarse == 6 (dicek dulu!)", "c_fill < 0.90 (teoritis ~0.827)"],
            ["lingkaran", "circ ≥ 0.80 & c_fill ≥ 0.87", "v_fine ≥ 7, aspek ≤ 1.25"],
        ],
        font_size=10.5, row_height=0.47, mono_cols=(0, 1)
    )

    add_card(s3, 0.65, 4.60, 6.45, 2.15, border_color=ACCENT)
    tb_note = s3.shapes.add_textbox(Inches(0.90), Inches(4.80), Inches(5.95), Inches(1.8))
    tf_n = tb_note.text_frame; tf_n.word_wrap = True
    pn1 = tf_n.paragraphs[0]
    pn1.text = "Catatan Teknis: Kenapa Segienam Dicek Sebelum Lingkaran?"
    pn1.font.name = FONT_SANS; pn1.font.size = Pt(12.5); pn1.font.bold = True; pn1.font.color.rgb = ACCENT; pn1.space_after = Pt(6)
    pn2 = tf_n.add_paragraph()
    pn2.text = "Secara matematis, circularity segienam beraturan adalah π√3 / 6 ≈ 0.907, hampir sama dengan lingkaran diskret (0.88–0.92). Karena itu, approxPolyDP dua skala (0.02P dan 0.012P) + circle_fill_ratio dipakai agar keduanya tidak tertukar."
    pn2.font.name = FONT_SANS; pn2.font.size = Pt(11.5); pn2.font.color.rgb = INK; pn2.line_spacing = 1.28

    add_card(s3, 7.35, 1.50, 5.33, 5.25)
    add_picture_fit(s3, "dataset/uji_2_lengkap_rotasi.png", 7.55, 1.65, 4.93, 2.05)
    add_picture_fit(s3, "outputs/uji_2_lengkap_rotasi_hasil.png", 7.55, 4.12, 4.93, 2.05)
    for y_cap, txt in [(3.76, "Input: uji_2_lengkap_rotasi.png"), (6.26, "Overlay: lingkaran=2; segitiga=1; kotak=2; bintang=2; segienam=2")]:
        tc = s3.shapes.add_textbox(Inches(7.42), Inches(y_cap), Inches(5.19), Inches(0.28))
        pc = tc.text_frame.paragraphs[0]; pc.alignment = PP_ALIGN.CENTER
        pc.text = txt; pc.font.name = FONT_MONO; pc.font.size = Pt(8.3); pc.font.color.rgb = MUTED

    # =========================================================
    # SLIDE 4: TAHAP 1 — HASIL & EDGE CASES
    # =========================================================
    s4 = prs.slides.add_slide(blank)
    set_bg(s4)
    add_header(s4, "Tahap 1 · Evaluasi", "Hasil Uji Dataset Sintetik & Analisis Kondisi Ekstrem", 4)

    add_table(
        s4, 0.65, 1.50, 7.85,
        [2.55, 0.65, 3.95, 0.70],
        ["Berkas Uji", "Fmt", "Output Konsol", "Hasil"],
        [
            ["uji_1_kombinasi_dasar.png", "PNG", "lingkaran=1; segitiga=3; kotak=2; bintang=1; segienam=0", "7/7"],
            ["uji_2_lengkap_rotasi.png", "PNG", "lingkaran=2; segitiga=1; kotak=2; bintang=2; segienam=2", "9/9"],
            ["uji_3_segienam_vs_lingkaran.png", "PNG", "lingkaran=3; segitiga=0; kotak=0; bintang=0; segienam=3", "6/6"],
            ["uji_4_format_bmp.bmp", "BMP", "lingkaran=1; segitiga=2; kotak=2; bintang=2; segienam=1", "8/8"],
            ["uji_5_kompresi_jpg.jpg", "JPG", "lingkaran=2; segitiga=1; kotak=1; bintang=1; segienam=1", "6/6"],
            ["uji_6_padat_12_objek.png", "PNG", "lingkaran=2; segitiga=3; kotak=2; bintang=2; segienam=3", "12/12"],
        ],
        font_size=9.5, row_height=0.50, mono_cols=(0, 2, 3)
    )

    add_card(s4, 8.70, 1.50, 3.98, 1.45, border_color=ACCENT)
    tb_m = s4.shapes.add_textbox(Inches(8.95), Inches(1.68), Inches(3.5), Inches(1.1))
    pm1 = tb_m.text_frame.paragraphs[0]
    pm1.text = "48 / 48 Objek (100%)"
    pm1.font.name = FONT_SANS; pm1.font.size = Pt(22); pm1.font.bold = True; pm1.font.color.rgb = ACCENT; pm1.space_after = Pt(4)
    pm2 = tb_m.text_frame.add_paragraph()
    pm2.text = "Lulus di 6 citra uji (.png, .bmp, .jpg) dengan variasi rotasi & skala."
    pm2.font.name = FONT_SANS; pm2.font.size = Pt(11); pm2.font.color.rgb = MUTED

    add_card(s4, 8.70, 3.15, 3.98, 3.60)
    t_ef = s4.shapes.add_textbox(Inches(8.95), Inches(3.35), Inches(3.5), Inches(0.35))
    pef = t_ef.text_frame.paragraphs[0]
    pef.text = "Eksperimen Kegagalan Tahap 1"
    pef.font.name = FONT_SANS; pef.font.size = Pt(14); pef.font.bold = True; pef.font.color.rgb = INK

    add_bullets(s4, 8.95, 3.82, 3.5, 2.75, [
        ("Objek Terlalu Kecil (r = 6 px)", "Luas segitiga & bintang turun di bawah min_area=80 px sehingga tersaring sebagai derau."),
        ("Sudut Sangat Tumpul (Blur 39×39)", "Segienam membulat menjadi lingkaran (c_fill=0.938); cekungan bintang terisi (sol=0.934) sehingga terbaca segienam."),
    ], font_size=11.5, space_after=10)

    # =========================================================
    # SLIDE 5: TAHAP 2 — DOMAIN & STRATEGI FITUR
    # =========================================================
    s5 = prs.slides.add_slide(blank)
    set_bg(s5)
    add_header(s5, "Tahap 2 · Domain & Dataset", "Domain Alat Tulis Kantor (ATK) & Fitur Invarian Skala", 5)

    add_table(
        s5, 0.65, 1.50, 7.25,
        [1.35, 1.85, 4.05],
        ["Kelas", "Sampel Asli", "Alasan Pemilihan Fitur Klasik"],
        [
            ["pulpen", "3 kalibrasi + 6 test", "Satu-satunya objek silinder ramping (Aspect Ratio sangat tinggi)"],
            ["penghapus", "3 kalibrasi + 7 test", "Balok padat bersudut tegas (Rectangularity & Solidity tertinggi)"],
            ["tipex", "3 kalibrasi + 7 test", "Bentuk kapsul/oval membulat (Rectangularity lebih rendah)"],
            ["gunting", "3 kalibrasi + 6 test", "Topologi unik: 2 lubang pegangan (Euler Number = -1)"],
            ["lakban", "3 kalibrasi + 7 test", "Cincin bulat dengan 1 lubang tengah besar (Euler Number = 0)"],
        ],
        font_size=10.5, row_height=0.58, mono_cols=(0,)
    )

    add_card(s5, 8.15, 1.50, 4.53, 5.25)
    t_s5 = s5.shapes.add_textbox(Inches(8.42), Inches(1.75), Inches(4.0), Inches(0.4))
    ps5 = t_s5.text_frame.paragraphs[0]
    ps5.text = "Prinsip Desain Dataset (25 Foto Asli)"
    ps5.font.name = FONT_SANS; ps5.font.size = Pt(15); ps5.font.bold = True; ps5.font.color.rgb = ACCENT

    add_bullets(s5, 8.42, 2.30, 4.0, 4.2, [
        ("Original Capture", "Seluruh 25 foto diambil langsung dengan kamera ponsel di atas kertas HVS putih polos."),
        ("Bebas Luas Piksel", "Jarak kamera dibuat bervariasi (dekat vs jauh), sehingga aturan tidak memakai luas piksel absolut."),
        ("Variasi Pencahayaan", "Mencakup cahaya terang merata, agak redup, hingga bayangan tipis alami."),
        ("Rotasi & Kombinasi", "Foto testing berisi kombinasi 2 hingga 5 benda sekaligus dengan orientasi acak."),
    ], font_size=12, space_after=11)

    # =========================================================
    # SLIDE 6: TAHAP 2 — ARSITEKTUR PIPELINE
    # =========================================================
    s6 = prs.slides.add_slide(blank)
    set_bg(s6)
    add_header(s6, "Tahap 2 · Pipeline", "Alur Pemrosesan Citra Dunia Nyata (pipeline.py)", 6)

    steps = [
        ("1. Pra-pemrosesan & Segmentasi", [
            ("Resize 1000 px", "Menyeragamkan skala foto kamera (~12 MP) agar ukuran kernel selalu konsisten."),
            ("Normalisasi Cahaya", "cv2.divide(gray, blur_bg) meredam gradasi lampu dan bayangan tipis."),
            ("Otsu + Saturasi HSV", "Gabungan Otsu inverse dan S > 45 agar bagian berwarna terang tetap utuh."),
        ]),
        ("2. Operasi Morfologi Biner", [
            ("Closing (2×, Elips 5×5)", "Menutup celah pantulan kilap cahaya pada bodi plastik dan logam."),
            ("Opening (1×, Elips 5×5)", "Membersihkan bintik derau latar tanpa merusak bentuk utama."),
            ("Jaga Lubang Objek", "Tidak memakai flood-fill penuh agar lubang gunting & lakban tetap terbaca."),
        ]),
        ("3. Ekstraksi Fitur & Rule-Based", [
            ("Hierarki RETR_CCOMP", "Memisahkan kontur luar dan kontur lubang dalam (>1.5% luas objek)."),
            ("Filter Tepi Kanvas", "Membuang garis bayangan tipis (≤18 px) yang menempel di pinggir foto."),
            ("Klasifikasi Terkalibrasi", "Aturan bertingkat berbasis Holes, Aspect Ratio, Rect, Solidity, Eccentricity."),
        ]),
    ]

    for idx, (st_title, st_items) in enumerate(steps):
        x = 0.65 + idx * 4.14
        add_card(s6, x, 1.62, 3.76, 5.02)
        bar_s = s6.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(1.62), Inches(3.76), Inches(0.06))
        bar_s.fill.solid(); bar_s.fill.fore_color.rgb = ACCENT; bar_s.line.fill.background()
        no_shadow(bar_s)

        tb_st = s6.shapes.add_textbox(Inches(x + 0.24), Inches(1.88), Inches(3.3), Inches(0.42))
        pst = tb_st.text_frame.paragraphs[0]
        pst.text = st_title
        pst.font.name = FONT_SANS; pst.font.size = Pt(14); pst.font.bold = True; pst.font.color.rgb = INK

        add_bullets(s6, x + 0.24, 2.46, 3.28, 3.9, st_items, font_size=12, space_after=12)

        if idx < 2:
            tb_arr = s6.shapes.add_textbox(Inches(x + 3.79), Inches(3.85), Inches(0.32), Inches(0.4))
            parr = tb_arr.text_frame.paragraphs[0]; parr.alignment = PP_ALIGN.CENTER
            parr.text = "→"; parr.font.name = FONT_SANS; parr.font.size = Pt(20); parr.font.bold = True; parr.font.color.rgb = ACCENT

    # =========================================================
    # SLIDE 7: TAHAP 2 — VISUALISASI BERTAHAP (test_09)
    # =========================================================
    s7 = prs.slides.add_slide(blank)
    set_bg(s7)
    add_header(s7, "Tahap 2 · Visualisasi Pipeline", "Proses Bertahap pada Sampel 5 Objek (test_09.jpg)", 7)

    pipe_imgs = [
        ("tahap2/outputs/pipeline_test_09/test_09_1_asli.png", "1. Citra Asli"),
        ("tahap2/outputs/pipeline_test_09/test_09_2_normalisasi.png", "2. Normalisasi Cahaya"),
        ("tahap2/outputs/pipeline_test_09/test_09_3_segmentasi.png", "3. Segmentasi (Otsu+HSV)"),
        ("tahap2/outputs/pipeline_test_09/test_09_4_morfologi.png", "4. Morfologi (5×5)"),
        ("tahap2/outputs/pipeline_test_09/test_09_5_hasil_akhir.png", "5. Hasil Deteksi Akhir"),
    ]
    for i, (ipath, cap) in enumerate(pipe_imgs):
        x = 0.65 + i * 2.45
        add_card(s7, x, 1.50, 2.25, 3.55)
        add_picture_fit(s7, ipath, x + 0.1, 1.62, 2.05, 2.98)
        tc = s7.shapes.add_textbox(Inches(x + 0.05), Inches(4.70), Inches(2.15), Inches(0.28))
        pc = tc.text_frame.paragraphs[0]; pc.alignment = PP_ALIGN.CENTER
        pc.text = cap; pc.font.name = FONT_SANS; pc.font.size = Pt(10.5); pc.font.bold = True; pc.font.color.rgb = INK

    add_code_box(s7, 0.65, 5.26, 12.03, 1.48, [
        "$ python3 object_detector.py dataset/testing/test_09.jpg -v",
        "Hasil Deteksi Objek: pulpen=1; penghapus=1; tipex=1; gunting=1; lakban=1",
        "  [1] penghapus | AR= 2.60 | sol=0.972 | rect=0.915 | holes=0    [4] gunting | AR= 2.26 | sol=0.458 | holes=3",
        "  [2] tipex     | AR= 2.04 | sol=0.850 | rect=0.601 | holes=1    [5] lakban  | AR= 1.09 | circ=0.837 | holes=1",
        "  [3] pulpen    | AR=12.67 | sol=0.919 | ecc =0.999 | holes=0",
    ], font_size=10)

    # =========================================================
    # SLIDE 8: TAHAP 2 — TABEL KALIBRASI FITUR
    # =========================================================
    s8 = prs.slides.add_slide(blank)
    set_bg(s8)
    add_header(s8, "Tahap 2 · Kalibrasi", "Profil Rentang Fitur dari 15 Foto Kalibrasi Asli", 8)

    add_table(
        s8, 0.65, 1.50, 12.03,
        [1.30, 1.45, 1.35, 1.35, 1.35, 1.35, 0.78, 3.10],
        ["Kelas", "Aspect Ratio", "Circularity", "Solidity", "Rect", "Eccentricity", "Holes", "Aturan Terkalibrasi"],
        [
            ["pulpen", rng("pulpen", "aspect_ratio"), rng("pulpen", "circularity"), rng("pulpen", "solidity"), rng("pulpen", "rectangularity"), rng("pulpen", "eccentricity"), "0", "AR ≥ 7.0 & ecc ≥ 0.96"],
            ["penghapus", rng("penghapus", "aspect_ratio"), rng("penghapus", "circularity"), rng("penghapus", "solidity"), rng("penghapus", "rectangularity"), rng("penghapus", "eccentricity"), "0", "Holes=0, Rect ≥ 0.80, Sol ≥ 0.93"],
            ["tipex", rng("tipex", "aspect_ratio"), rng("tipex", "circularity"), rng("tipex", "solidity"), rng("tipex", "rectangularity"), rng("tipex", "eccentricity"), "0", "Holes=0, AR < 3.5, Rect < 0.80"],
            ["gunting", rng("gunting", "aspect_ratio"), rng("gunting", "circularity"), rng("gunting", "solidity"), rng("gunting", "rectangularity"), rng("gunting", "eccentricity"), "2", "Holes ≥ 2, AR ≥ 1.5, Sol < 0.75"],
            ["lakban", rng("lakban", "aspect_ratio"), rng("lakban", "circularity"), rng("lakban", "solidity"), rng("lakban", "rectangularity"), rng("lakban", "eccentricity"), "1", "Holes=1, Circ ≥ 0.60, AR ≤ 1.50"],
        ],
        font_size=10, row_height=0.52, mono_cols=(0, 1, 2, 3, 4, 5, 6, 7)
    )

    add_card(s8, 0.65, 5.02, 12.03, 1.70, border_color=ACCENT)
    tb_cal = s8.shapes.add_textbox(Inches(0.95), Inches(5.22), Inches(11.45), Inches(1.3))
    tf_cal = tb_cal.text_frame; tf_cal.word_wrap = True
    pc1 = tf_cal.paragraphs[0]
    pc1.text = "Temuan Nyata dari Kalibrasi (Mengapa Feature Profiling Wajib Dilakukan):"
    pc1.font.name = FONT_SANS; pc1.font.size = Pt(13); pc1.font.bold = True; pc1.font.color.rgb = ACCENT; pc1.space_after = Pt(6)
    pc2 = tf_cal.add_paragraph()
    pc2.text = "Sebelum kalibrasi, ambang awal pulpen dipasang pada AR ≥ 3.8. Namun pada foto asli IMG_5989.jpg, penghapus yang diletakkan menyamping memiliki AR = 5.11, sedangkan pulpen berada di rentang AR = 9.82–16.32. Menggeser batas pulpen ke AR ≥ 7.0 memisahkan kedua kelas dengan margin lebar (kalibrasi 15/15 = 100%)."
    pc2.font.name = FONT_SANS; pc2.font.size = Pt(12); pc2.font.color.rgb = INK; pc2.line_spacing = 1.28

    # =========================================================
    # SLIDE 9: TAHAP 2 — EVALUASI TESTING (10/10)
    # =========================================================
    s9 = prs.slides.add_slide(blank)
    set_bg(s9)
    add_header(s9, "Tahap 2 · Evaluasi", "Akurasi 100% pada 10 Citra Testing Dunia Nyata (33/33 Objek)", 9)

    add_card(s9, 0.65, 1.50, 12.03, 0.68, border_color=ACCENT)
    tb_sum = s9.shapes.add_textbox(Inches(0.92), Inches(1.66), Inches(11.5), Inches(0.38))
    ps9 = tb_sum.text_frame.paragraphs[0]
    ps9.text = "10 / 10 Citra PASS   ·   33 / 33 Objek Tepat (100.0%)   ·   Kombinasi 2–5 objek pada kondisi terang, redup, & bayangan tipis"
    ps9.font.name = FONT_SANS; ps9.font.size = Pt(13); ps9.font.bold = True; ps9.font.color.rgb = INK

    test_samples = [
        ("tahap2/outputs/testing/test_04_hasil.png", "test_04 (3 objek, bayangan tipis) — 3/3 PASS"),
        ("tahap2/outputs/testing/test_06_hasil.png", "test_06 (3 objek, cahaya redup) — 3/3 PASS"),
        ("tahap2/outputs/testing/test_10_hasil.png", "test_10 (5 objek, rotasi acak & redup) — 5/5 PASS"),
    ]
    for i, (tpath, tcap) in enumerate(test_samples):
        x = 0.65 + i * 4.10
        add_card(s9, x, 2.40, 3.83, 4.40)
        add_picture_fit(s9, tpath, x + 0.14, 2.55, 3.55, 3.68)
        tc = s9.shapes.add_textbox(Inches(x + 0.10), Inches(6.38), Inches(3.63), Inches(0.32))
        pc = tc.text_frame.paragraphs[0]; pc.alignment = PP_ALIGN.CENTER
        pc.text = tcap; pc.font.name = FONT_SANS; pc.font.size = Pt(10.5); pc.font.bold = True; pc.font.color.rgb = INK

    # =========================================================
    # SLIDE 10: ANALISIS KEGAGALAN & DEMO LIVE
    # =========================================================
    s10 = prs.slides.add_slide(blank)
    set_bg(s10)
    add_header(s10, "Analisis & Demo", "Analisis Kegagalan Eksperimental & Rencana Demo Live", 10)

    add_table(
        s10, 0.65, 1.50, 6.95,
        [1.15, 1.05, 4.75],
        ["morph_ksize", "Objek", "Dampak pada test_09.jpg"],
        [
            ["5 × 5", "5 (Tepat)", "Optimal — kilap tertutup, lubang gunting & lakban terjaga"],
            ["15 × 15", "6 (Salah)", "Muncul 1 kontur semu tambahan (terbaca sebagai tipex)"],
            ["25 × 25", "5 (Salah)", "Lubang gunting & lakban tertutup closing → jadi tipex"],
        ],
        font_size=10, row_height=0.52, mono_cols=(0,)
    )

    add_card(s10, 0.65, 3.85, 6.95, 2.90)
    t_fail = s10.shapes.add_textbox(Inches(0.92), Inches(4.06), Inches(6.4), Inches(0.35))
    pf = t_fail.text_frame.paragraphs[0]
    pf.text = "Faktor Kegagalan Dunia Nyata Lainnya"
    pf.font.name = FONT_SANS; pf.font.size = Pt(13.5); pf.font.bold = True; pf.font.color.rgb = INK
    add_bullets(s10, 0.92, 4.50, 6.4, 2.1, [
        ("Bayangan Tangan Pekat", "Saat bayangan menempel ke penghapus, Otsu menyatukan keduanya (AR turun ke 1.07–1.30)."),
        ("Material Transparan", "Bodi plastik abu-abu tipex memunculkan lubang semu dari gulungan pita di dalamnya."),
        ("Objek Menempel", "Kontur RETR_CCOMP menganggap dua benda bersentuhan sebagai satu objek."),
    ], font_size=11.5, space_after=8)

    add_card(s10, 7.85, 1.50, 4.83, 5.25, border_color=ACCENT)
    t_demo = s10.shapes.add_textbox(Inches(8.12), Inches(1.75), Inches(4.3), Inches(0.38))
    pd = t_demo.text_frame.paragraphs[0]
    pd.text = "Perintah Demo Live"
    pd.font.name = FONT_SANS; pd.font.size = Pt(15.5); pd.font.bold = True; pd.font.color.rgb = ACCENT

    add_code_box(s10, 8.12, 2.28, 4.29, 2.68, [
        "# 1. Demo Tahap 1 (Sintetik Biner)",
        "python3 shape_detector.py \\",
        "  dataset/uji_2_lengkap_rotasi.png -v",
        "",
        "# 2. Demo Tahap 2 (1 Foto Dunia Nyata)",
        "cd tahap2",
        "python3 object_detector.py \\",
        "  dataset/testing/test_09.jpg -v",
        "",
        "# 3. Evaluasi Batch 10 Foto Testing",
        "python3 evaluate_testing.py",
    ], font_size=9.5)

    tb_tip = s10.shapes.add_textbox(Inches(8.12), Inches(5.25), Inches(4.29), Inches(1.25))
    tf_tip = tb_tip.text_frame; tf_tip.word_wrap = True
    ptip = tf_tip.paragraphs[0]
    ptip.text = "Siap uji langsung dengan foto baru di tempat menggunakan kertas HVS putih dan 5 benda ATK."
    ptip.font.name = FONT_SANS; ptip.font.size = Pt(11.5); ptip.font.color.rgb = MUTED; ptip.line_spacing = 1.28

    prs.save(out_path)
    print(f"Slide presentasi berhasil dibuat: {out_path} ({len(prs.slides)} slide)")


if __name__ == "__main__":
    build_presentation()
