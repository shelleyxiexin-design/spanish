from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

OUT = "C1_Grammar_Clinic_Week_01.docx"
BLUE = RGBColor(31, 78, 121)
INK = RGBColor(35, 43, 52)
MUTED = RGBColor(95, 105, 115)
PALE = "E8EEF5"

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.5), Inches(11)
sec.top_margin = sec.bottom_margin = sec.left_margin = sec.right_margin = Inches(1)
sec.header_distance = sec.footer_distance = Inches(.492)

styles = doc.styles
normal = styles["Normal"]
normal.font.name = "Calibri"; normal.font.size = Pt(11); normal.font.color.rgb = INK
normal._element.rPr.rFonts.set(qn("w:ascii"), "Calibri"); normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
normal.paragraph_format.space_after = Pt(6); normal.paragraph_format.line_spacing = 1.25
for name, size, before, after in [("Heading 1",16,18,10),("Heading 2",13,14,7),("Heading 3",12,10,5)]:
    st = styles[name]; st.font.name = "Calibri"; st.font.size = Pt(size); st.font.bold = True; st.font.color.rgb = BLUE
    st._element.rPr.rFonts.set(qn("w:ascii"), "Calibri"); st._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    st.paragraph_format.space_before = Pt(before); st.paragraph_format.space_after = Pt(after); st.paragraph_format.keep_with_next = True

def shade(paragraph, fill=PALE):
    pPr = paragraph._p.get_or_add_pPr(); shd = OxmlElement("w:shd"); shd.set(qn("w:fill"), fill); pPr.append(shd)

def title(text, size, color=INK, bold=True, after=4):
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(after)
    r = p.add_run(text); r.font.name = "Calibri"; r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = color
    r._element.rPr.rFonts.set(qn("w:ascii"), "Calibri"); r._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    return p

def question(n, text, lines=1):
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(4); p.paragraph_format.keep_together = True
    r = p.add_run(f"{n}.  "); r.bold = True; p.add_run(text)
    for _ in range(lines):
        a = doc.add_paragraph("____________________________________________________________________________")
        a.paragraph_format.space_after = Pt(5); a.paragraph_format.keep_together = True
        a.runs[0].font.color.rgb = RGBColor(175,180,185)

# Quiet running furniture
hp = sec.header.paragraphs[0]; hp.text = "PALABRA  /  C1 GRAMMAR CLINIC"; hp.style = normal
hp.runs[0].font.size = Pt(9); hp.runs[0].font.bold = True; hp.runs[0].font.color.rgb = MUTED
fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
fr = fp.add_run("Week 01  •  Urban life and housing"); fr.font.size = Pt(9); fr.font.color.rgb = MUTED

title("C1 GRAMMAR CLINIC", 10, BLUE, True, 10)
title("La ciudad que queremos", 25, INK, True, 3)
title("Week 01 · Advanced grammar in context", 13, MUTED, False, 14)

p = doc.add_paragraph(); shade(p)
p.paragraph_format.space_before = Pt(4); p.paragraph_format.space_after = Pt(14)
r = p.add_run("20 MINUTES  |  25 POINTS  |  NO DICTIONARY\n"); r.bold = True; r.font.color.rgb = BLUE
p.add_run("Focus: subjunctive in relative clauses and concessions, discourse connectors, and natural reformulation.")

p = doc.add_paragraph()
p.add_run("Name: ").bold = True; p.add_run("____________________________     ")
p.add_run("Date: ").bold = True; p.add_run("________________")

doc.add_heading("A · La vivienda ideal", level=1)
p = doc.add_paragraph("Complete each sentence with the correct form of the verb in brackets. Decide whether the indicative or subjunctive is required.")
p.runs[0].italic = True
items = [
    "El ayuntamiento busca un solar que __________ (permitir) construir viviendas sin eliminar las zonas verdes.",
    "Conozco un barrio donde todavía __________ (haber) comercios familiares y alquileres razonables.",
    "No hay ninguna medida que __________ (resolver) por sí sola el problema de la vivienda.",
    "Quienes __________ (cumplir) los requisitos podrán solicitar la ayuda a partir del lunes.",
    "Necesitamos arquitectos que __________ (saber) integrar accesibilidad y sostenibilidad.",
    "Visitamos dos edificios que ya __________ (incorporar) sistemas de reutilización de agua.",
    "Por mucho que los promotores lo __________ (negar), la reforma provocará un aumento de precios.",
    "Aunque el proyecto __________ (parecer) ambicioso, dispone ya de financiación suficiente."
]
for i,x in enumerate(items,1): question(i,x,0)

doc.add_heading("B · Conectar ideas con precisión", level=1)
p = doc.add_paragraph("Choose the best connector. Use each option once; one option is extra.")
p.runs[0].italic = True
box = doc.add_paragraph("ahora bien  ·  de ahí que  ·  aun así  ·  siempre que  ·  por más que  ·  a medida que")
box.alignment = WD_ALIGN_PARAGRAPH.CENTER; shade(box, "F3F5F7")
connect = [
    "Se han ampliado las líneas de metro; __________, muchos barrios periféricos siguen mal conectados.",
    "La demanda supera ampliamente la oferta, __________ los precios no hayan dejado de subir.",
    "Se autorizarán terrazas adicionales __________ no dificulten el paso de los peatones.",
    "__________ crece la ciudad, resulta más urgente proteger los espacios comunes.",
    "__________ se anuncien nuevas promociones, no bastarán sin una política de alquiler estable."
]
for i,x in enumerate(connect,9): question(i,x,0)

sec2 = doc.add_section(WD_SECTION.NEW_PAGE)
sec2.page_width, sec2.page_height = Inches(8.5), Inches(11)
sec2.top_margin = sec2.bottom_margin = sec2.left_margin = sec2.right_margin = Inches(1)
sec2.header_distance = sec2.footer_distance = Inches(.492)
doc.add_heading("C · Reformulación avanzada", level=1)
p = doc.add_paragraph("Rewrite each sentence using the expression given. Preserve the meaning and make any necessary grammatical changes.")
p.runs[0].italic = True
rewrites = [
    ("El consistorio ignoró las protestas y aprobó el plan.", "pese a que", 2),
    ("Solo apoyaremos la reforma si se garantiza el realojo de los vecinos.", "a condición de que", 2),
    ("Probablemente la peatonalización reducirá el ruido.", "es de esperar que", 2),
    ("No importa cuánto inviertan: sin mantenimiento, el parque se deteriorará.", "por mucho que", 2),
    ("La falta de transporte nocturno explica que muchos residentes utilicen el coche.", "de ahí que", 2),
]
for i,(s,c,l) in enumerate(rewrites,14):
    p=doc.add_paragraph(); p.paragraph_format.space_after=Pt(2); p.add_run(f"{i}.  ").bold=True; p.add_run(s); p.add_run(f"  [{c}]").italic=True
    for _ in range(l):
        a=doc.add_paragraph("____________________________________________________________________________"); a.paragraph_format.space_after=Pt(2); a.runs[0].font.color.rgb=RGBColor(175,180,185)

doc.add_heading("D · Detectar y corregir", level=1)
p = doc.add_paragraph("Each sentence contains one grammatical or usage error. Correct it; do not rewrite anything else.")
p.runs[0].italic = True
errors = [
    "Buscamos una solución que protege tanto a propietarios como a inquilinos.",
    "A pesar de que sea una zona céntrica, el barrio conserva su carácter residencial.",
    "Fue entonces cuando los vecinos se dieron cuenta que faltaba un estudio ambiental.",
    "No se aprobará el proyecto a menos que no reduzcan su altura.",
    "La medida beneficiará sobre todo a las personas quienes viven lejos del centro."
]
for i,x in enumerate(errors,19): question(i,x,1)

doc.add_heading("E · Producción breve", level=1)
p = doc.add_paragraph("Write 80–100 words in response to the prompt. Include all three structures shown below.")
p.runs[0].italic = True
p = doc.add_paragraph("Tu barrio recibirá una gran inversión. ¿Qué cambios apoyarías y qué riesgos deberían evitarse?")
p.runs[0].bold = True
req = doc.add_paragraph("Required: ① a relative clause with the subjunctive   ② a concessive structure   ③ a result connector")
shade(req, "F3F5F7")
for _ in range(7):
    a=doc.add_paragraph("____________________________________________________________________________"); a.paragraph_format.space_after=Pt(2); a.runs[0].font.color.rgb=RGBColor(175,180,185)

p=doc.add_paragraph("When you finish", style="Heading 2")
doc.add_paragraph("Send the completed document back to your tutor. Corrections will cover accuracy, naturalness, register, and one personalised grammar target for next week.")

doc.core_properties.title = "C1 Grammar Clinic — Week 01"
doc.core_properties.subject = "Spanish C1 themed grammar test"
doc.core_properties.author = "Palabra Spanish Tutor"
doc.save(OUT)
print(OUT)
