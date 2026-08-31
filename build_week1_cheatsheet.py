from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

OUT = "C1_Grammar_Cheatsheet_Week_01.docx"
BLUE = RGBColor(31, 78, 121)
INK = RGBColor(35, 43, 52)
MUTED = RGBColor(92, 102, 112)
GREEN = RGBColor(26, 122, 74)
RED = RGBColor(176, 50, 50)
PALE = "E8EEF5"
LIGHT = "F4F6F9"

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.5), Inches(11)
sec.top_margin = sec.bottom_margin = sec.left_margin = sec.right_margin = Inches(1)
sec.header_distance = sec.footer_distance = Inches(.492)

def font(run, size=None, color=None, bold=None, italic=None):
    run.font.name = "Calibri"
    run._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
    run._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    if size: run.font.size = Pt(size)
    if color: run.font.color.rgb = color
    if bold is not None: run.bold = bold
    if italic is not None: run.italic = italic

normal = doc.styles["Normal"]
normal.font.name = "Calibri"; normal.font.size = Pt(11); normal.font.color.rgb = INK
normal._element.rPr.rFonts.set(qn("w:ascii"), "Calibri"); normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
normal.paragraph_format.space_before = Pt(0); normal.paragraph_format.space_after = Pt(6); normal.paragraph_format.line_spacing = 1.25
for name, size, before, after, color in [("Heading 1",16,18,10,BLUE),("Heading 2",13,14,7,BLUE),("Heading 3",12,10,5,RGBColor(31,77,120))]:
    st=doc.styles[name]; st.font.name="Calibri"; st.font.size=Pt(size); st.font.bold=True; st.font.color.rgb=color
    st._element.rPr.rFonts.set(qn("w:ascii"),"Calibri"); st._element.rPr.rFonts.set(qn("w:hAnsi"),"Calibri")
    st.paragraph_format.space_before=Pt(before); st.paragraph_format.space_after=Pt(after); st.paragraph_format.keep_with_next=True

# Explicit list styles using compact-reference tokens.
for style_name in ("List Bullet", "List Number"):
    st=doc.styles[style_name]; st.font.name="Calibri"; st.font.size=Pt(11)
    st.paragraph_format.left_indent=Inches(.375); st.paragraph_format.first_line_indent=Inches(-.188)
    st.paragraph_format.space_after=Pt(4); st.paragraph_format.line_spacing=1.25

def shade_cell(cell, fill):
    tcPr=cell._tc.get_or_add_tcPr(); shd=tcPr.find(qn("w:shd"))
    if shd is None: shd=OxmlElement("w:shd"); tcPr.append(shd)
    shd.set(qn("w:fill"), fill)

def cell_margins(cell, top=80, start=120, bottom=80, end=120):
    tcPr=cell._tc.get_or_add_tcPr(); tcMar=tcPr.first_child_found_in("w:tcMar")
    if tcMar is None: tcMar=OxmlElement("w:tcMar"); tcPr.append(tcMar)
    for m,v in (("top",top),("start",start),("bottom",bottom),("end",end)):
        el=tcMar.find(qn(f"w:{m}"))
        if el is None: el=OxmlElement(f"w:{m}"); tcMar.append(el)
        el.set(qn("w:w"),str(v)); el.set(qn("w:type"),"dxa")

def set_table_geometry(table, widths):
    table.autofit=False
    tblPr=table._tbl.tblPr
    tblW=tblPr.find(qn("w:tblW")); tblW.set(qn("w:w"),"9360"); tblW.set(qn("w:type"),"dxa")
    ind=tblPr.find(qn("w:tblInd"))
    if ind is None: ind=OxmlElement("w:tblInd"); tblPr.append(ind)
    ind.set(qn("w:w"),"120"); ind.set(qn("w:type"),"dxa")
    grid=table._tbl.tblGrid
    for child in list(grid): grid.remove(child)
    for width in widths:
        col=OxmlElement("w:gridCol"); col.set(qn("w:w"),str(width)); grid.append(col)
    for row in table.rows:
        for cell,width in zip(row.cells,widths):
            cell.width=Inches(width/1440); cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER; cell_margins(cell)
            tcW=cell._tc.get_or_add_tcPr().find(qn("w:tcW")); tcW.set(qn("w:w"),str(width)); tcW.set(qn("w:type"),"dxa")

def callout(label, text, fill=LIGHT, color=BLUE):
    t=doc.add_table(rows=1, cols=1); set_table_geometry(t,[9360]); t.style="Table Grid"; shade_cell(t.cell(0,0),fill)
    p=t.cell(0,0).paragraphs[0]; p.paragraph_format.space_after=Pt(0)
    r=p.add_run(label+"  "); font(r,10.5,color,True); r=p.add_run(text); font(r,10.5,INK)
    doc.add_paragraph().paragraph_format.space_after=Pt(0)

def add_example(bad, good, why):
    p=doc.add_paragraph(); p.paragraph_format.space_after=Pt(2)
    r=p.add_run("Avoid  "); font(r,10,RED,True); r=p.add_run(bad); font(r,10,RED)
    p=doc.add_paragraph(); p.paragraph_format.space_after=Pt(2)
    r=p.add_run("Use     "); font(r,10,GREEN,True); r=p.add_run(good); font(r,10,GREEN)
    p=doc.add_paragraph(why); p.paragraph_format.left_indent=Inches(.42); p.paragraph_format.space_after=Pt(7)
    font(p.runs[0],9.5,MUTED,False,True)

def restart_decimal_numbering(paragraphs):
    numbering = doc.part.numbering_part.element
    existing = [int(x.get(qn("w:numId"))) for x in numbering.findall(qn("w:num"))]
    num_id = max(existing, default=0) + 1
    num = OxmlElement("w:num"); num.set(qn("w:numId"), str(num_id))
    abstract = OxmlElement("w:abstractNumId"); abstract.set(qn("w:val"), "7"); num.append(abstract)
    override = OxmlElement("w:lvlOverride"); override.set(qn("w:ilvl"), "0")
    start = OxmlElement("w:startOverride"); start.set(qn("w:val"), "1"); override.append(start); num.append(override)
    numbering.append(num)
    for paragraph in paragraphs:
        pPr = paragraph._p.get_or_add_pPr(); numPr = pPr.find(qn("w:numPr"))
        if numPr is None: numPr=OxmlElement("w:numPr"); pPr.append(numPr)
        ilvl=OxmlElement("w:ilvl"); ilvl.set(qn("w:val"),"0")
        numId=OxmlElement("w:numId"); numId.set(qn("w:val"),str(num_id))
        numPr.append(ilvl); numPr.append(numId)

# Header/footer
hp=sec.header.paragraphs[0]; hp.text="PALABRA  /  C1 GRAMMAR CLINIC"; font(hp.runs[0],9,MUTED,True)
fp=sec.footer.paragraphs[0]; fp.alignment=WD_ALIGN_PARAGRAPH.RIGHT
fr=fp.add_run("Week 01  •  Grammar review"); font(fr,9,MUTED)

p=doc.add_paragraph(); p.paragraph_format.space_after=Pt(4)
r=p.add_run("C1 GRAMMAR CHEAT SHEET"); font(r,10,BLUE,True)
p=doc.add_paragraph(); p.paragraph_format.space_after=Pt(3)
r=p.add_run("Subjunctive, concessions & connectors"); font(r,24,INK,True)
p=doc.add_paragraph("A focused review of the grammar from La ciudad que queremos"); p.paragraph_format.space_after=Pt(14); font(p.runs[0],12.5,MUTED,False,True)
callout("THE BIG IDEA", "First identify the meaning: is the information factual and specific, or desired, uncertain, hypothetical, conditional or presented as a result? Then choose the mood and form the verb correctly.")

doc.add_heading("1 · Forming the present subjunctive", level=1)
p=doc.add_paragraph(); p.add_run("Reliable method: ").bold=True; p.add_run("take the yo form of the present indicative → remove -o → add the opposite ending.")
t=doc.add_table(rows=3, cols=4); t.style="Table Grid"; set_table_geometry(t,[1800,2520,2520,2520])
data=[
    ("Verb type","yo base","Subjunctive endings","Example"),
    ("-AR","hablo → habl-","-e, -es, -e, -emos, -éis, -en","negar → nieguen"),
    ("-ER / -IR","conozco → conozc-","-a, -as, -a, -amos, -áis, -an","saber → sepan"),
]
for i,row in enumerate(data):
    for j,text in enumerate(row):
        c=t.cell(i,j); c.text=text
        if i==0: shade_cell(c,PALE)
        for r in c.paragraphs[0].runs: font(r,9.5,INK,i==0)

p=doc.add_paragraph(); p.paragraph_format.space_before=Pt(7); p.paragraph_format.space_after=Pt(3)
r=p.add_run("Forms to memorise from your test"); font(r,10.5,BLUE,True)
p=doc.add_paragraph("sea (ser)  ·  haya (haber)  ·  sepa/sepan (saber)  ·  pueda/puedan (poder)  ·  resuelva (resolver)  ·  niegue/nieguen (negar)")
font(p.runs[0],10.5,INK,True)
callout("AGREEMENT CHECK", "Find the subject inside the subordinate clause. Necesitamos arquitectos que sepan... (plural), not sepa. Los residentes puedan..., not pueda.", "FFF4D6", RGBColor(122,90,0))

doc.add_section(WD_SECTION.NEW_PAGE)
doc.add_heading("2 · Relative clauses: indicative or subjunctive?", level=1)
t=doc.add_table(rows=3, cols=3); t.style="Table Grid"; set_table_geometry(t,[1800,3420,4140])
rows=[
    ("Meaning","Mood","Example"),
    ("Specific, known, existing","Indicative","Conozco un barrio donde todavía hay comercios familiares."),
    ("Unknown, desired, denied or nonexistent","Subjunctive","Busco un barrio que tenga alquileres razonables.\nNo hay ninguna medida que resuelva todo."),
]
for i,row in enumerate(rows):
    for j,text in enumerate(row):
        c=t.cell(i,j); c.text=text
        if i==0: shade_cell(c,PALE)
        for r in c.paragraphs[0].runs: font(r,9.5,INK,i==0)
callout("FAST QUESTION", "Can you point to the person or thing as a known reality? Yes → indicative. No / not yet / it may not exist → subjunctive.")

doc.add_section(WD_SECTION.NEW_PAGE)
doc.add_heading("3 · High-value triggers", level=1)
t=doc.add_table(rows=8, cols=3); t.style="Table Grid"; set_table_geometry(t,[2340,1980,5040])
rows=[
    ("Expression","Usual mood","Example"),
    ("de ahí que","Subjunctive","Falta transporte, de ahí que muchos utilicen el coche."),
    ("es de esperar que","Subjunctive","Es de esperar que la reforma reduzca el ruido."),
    ("a condición de que","Subjunctive","Lo apoyaremos a condición de que se garantice el realojo."),
    ("siempre que","Subjunctive","Se permitirá siempre que no dificulte el paso."),
    ("a menos que","Subjunctive","No se aprobará a menos que reduzcan su altura."),
    ("por mucho/más que","Subjunctive","Por mucho que inviertan, no bastará."),
    ("a medida que","Usually indicative","A medida que crece la ciudad, aumenta la demanda."),
]
for i,row in enumerate(rows):
    for j,text in enumerate(row):
        c=t.cell(i,j); c.text=text
        if i==0: shade_cell(c,PALE)
        for r in c.paragraphs[0].runs: font(r,9.2,INK,i==0)

doc.add_heading("4 · Concessions: aunque / a pesar de que", level=1)
p=doc.add_paragraph(style="List Bullet"); p.add_run("Indicative: ").bold=True; p.add_run("the speaker presents the information as a known fact. Aunque el proyecto parece ambicioso, ya tiene financiación.")
p=doc.add_paragraph(style="List Bullet"); p.add_run("Subjunctive: ").bold=True; p.add_run("the fact is hypothetical, irrelevant to the result, or conceded without commitment. Aunque parezca ambicioso, lo apoyaremos.")
p=doc.add_paragraph(style="List Bullet"); p.add_run("A pesar de que ").bold=True; p.add_run("follows the same contrast: es for an acknowledged fact; sea for a hypothetical or distancing interpretation.")

doc.add_section(WD_SECTION.NEW_PAGE)
doc.add_heading("5 · Other corrections worth keeping", level=1)
add_example("se dieron cuenta que...", "se dieron cuenta de que...", "The expression is darse cuenta de algo; before a clause, keep de: darse cuenta de que.")
add_example("las personas quienes viven lejos", "las personas que viven lejos", "Use que in a restrictive relative clause. Quienes is common after a preposition or in a non-restrictive clause: las personas, quienes...")
add_example("apoyaría de construir un parque", "apoyaría la construcción de un parque", "Apoyar takes a direct object, without de. You can also say apoyaría que se construyera un parque.")
add_example("de ahí que es imprescindible", "de ahí que sea imprescindible", "De ahí que expresses a consequence and selects the subjunctive.")

doc.add_section(WD_SECTION.NEW_PAGE)
doc.add_heading("6 · Your five-second decision routine", level=1)
for text in [
    "Spot the trigger or relative clause.",
    "Ask: fact/specific reality, or uncertainty/desire/condition/concession/result?",
    "Choose indicative or subjunctive.",
    "Find the subordinate clause's subject.",
    "Conjugate and check stem changes plus singular/plural agreement.",
]: doc.add_paragraph(text, style="List Number")

doc.add_heading("Quick self-check", level=1)
qs=[
    "Busco una zona que ________ (tener) buenos servicios.",
    "Conozco una zona que ________ (tener) buenos servicios.",
    "La demanda es alta, de ahí que los precios ________ (subir).",
    "Por mucho que ellos lo ________ (negar), el problema existe.",
    "Es de esperar que la medida ________ (resolver) parte del problema.",
    "No se aprobará a menos que ________ (reducir) la altura.",
    "Fue entonces cuando se dieron cuenta ___ que faltaba información.",
    "A medida que la ciudad ________ (crecer), aumenta el tráfico.",
]
self_check_paragraphs=[]
for q in qs:
    p=doc.add_paragraph(style="List Number"); p.add_run(q); self_check_paragraphs.append(p)
restart_decimal_numbering(self_check_paragraphs)

callout("ANSWERS", "1 tenga  ·  2 tiene  ·  3 suban  ·  4 nieguen  ·  5 resuelva  ·  6 reduzcan  ·  7 de  ·  8 crece", "EAF6EE", GREEN)

doc.add_heading("One sentence to remember", level=1)
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=p.add_run("Trigger → meaning → mood → subject → correct ending."); font(r,15,BLUE,True)

# LibreOffice can place the first paragraph of alternating DOCX sections too
# close to the page edge; this named override restores the intended breathing room.
for paragraph in doc.paragraphs:
    if paragraph.text.startswith(("2 ·", "5 ·")):
        paragraph.paragraph_format.space_before = Pt(52)

doc.core_properties.title="C1 Grammar Cheat Sheet — Week 01"
doc.core_properties.subject="Subjunctive, concessions and connectors"
doc.core_properties.author="Palabra Spanish Tutor"
doc.save(OUT)
print(OUT)
