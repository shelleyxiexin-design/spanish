from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_BREAK
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from copy import deepcopy

SRC = "C1_Grammar_Clinic_Week_01.docx"
OUT = "C1_Grammar_Clinic_Week_01_MARKED.docx"
GREEN = RGBColor(26, 122, 74)
RED = RGBColor(180, 45, 45)
BLUE = RGBColor(31, 78, 121)
MUTED = RGBColor(90, 100, 110)

doc = Document(SRC)

def section_before(paragraph):
    """Insert a real next-page section break before a paragraph."""
    break_p = OxmlElement("w:p")
    ppr = OxmlElement("w:pPr")
    sectpr = deepcopy(doc.sections[-1]._sectPr)
    type_el = sectpr.find(qn("w:type"))
    if type_el is None:
        type_el = OxmlElement("w:type"); sectpr.insert(0, type_el)
    type_el.set(qn("w:val"), "nextPage")
    ppr.append(sectpr); break_p.append(ppr)
    paragraph._p.addprevious(break_p)

def after(paragraph, text, correct=False):
    new = paragraph._parent.add_paragraph()
    new._p.getparent().remove(new._p)
    paragraph._p.addnext(new._p)
    new.paragraph_format.left_indent = Pt(14)
    new.paragraph_format.space_before = Pt(0)
    new.paragraph_format.space_after = Pt(5)
    new.paragraph_format.keep_together = True
    r = new.add_run(("✓ " if correct else "→ ") + text)
    r.font.name = "Calibri"; r.font.size = Pt(9.5); r.font.bold = True
    r.font.color.rgb = GREEN if correct else RED
    r._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
    r._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    return new

# Work from the original paragraph list so inserted notes do not shift indices.
p = list(doc.paragraphs)
for idx in (15, 41, 55):
    section_before(p[idx])
for idx in (15, 24, 41, 55):
    p[idx].paragraph_format.space_before = Pt(52)
notes = {
  7: ("Correct: permita. The antecedent is sought but not identified, so use the subjunctive.", True),
  8: ("Preferred: hay. Conozco un barrio presents a specific, known place, so the indicative is natural.", False),
  9: ("Correct form: resuelva. Resolver has the stem change o → ue in the present subjunctive.", False),
 10: ("Correct form: cumplen. Quienes refers to the actual people who meet the requirements.", False),
 11: ("Correct form: sepan. The subject arquitectos is plural; the antecedent is unspecified.", False),
 12: ("Correct: habían incorporado (or incorporaron, depending on the intended timeline). The subject is plural.", False),
 13: ("Correct form: nieguen. Por mucho que normally introduces the subjunctive here.", False),
 18: ("Correct: aun así.", True),
 19: ("Correct: de ahí que + subjunctive.", True),
 20: ("Correct: siempre que + subjunctive.", True),
 21: ("Correct: a medida que.", True),
 22: ("Correct: por más que + subjunctive.", True),
 27: ("Suggested answer: Pese a que el público protestó, el consistorio ignoró las protestas y aprobó el plan. Avoid ignorólo; the direct-object pronoun would be las, but repeating las protestas is clearest.", False),
 30: ("Correct: A condición de que se garantice el realojo de los vecinos, apoyaremos la reforma.", True),
 33: ("Correct: Es de esperar que la peatonalización reduzca el ruido. Es de esperar que requires the subjunctive.", False),
 36: ("Correct: Por mucho que inviertan, sin mantenimiento, el parque se deteriorará. Keep the original condition and use the subjunctive inviertan.", False),
 39: ("Correct: La falta de transporte nocturno explica la situación, de ahí que muchos residentes utilicen el coche. De ahí que requires the subjunctive.", False),
 44: ("Correct: proteja.", True),
 47: ("Correct: A pesar de que es una zona céntrica... The place is presented as a known fact; keep que and use the indicative.", False),
 50: ("Correct: Fue entonces cuando los vecinos se dieron cuenta de que faltaba un estudio ambiental. The key correction is darse cuenta de que.", False),
 52: ("Correct: remove no after a menos que. The trigger already expresses the negative condition.", True),
 54: ("Correct: use que after personas; quienes cannot introduce this restrictive relative clause without a preposition/comma.", True),
 59: ("Strong ideas and all three target structures were attempted. Key corrections: apoyar la construcción; un parque en el que los vecinos puedan pasar tiempo; conectar → se conecten; de ahí que sea imprescindible que los residentes puedan ofrecer apoyo; cuando otros lo necesiten. The response is also slightly under 80 words.", False),
}
for idx in sorted(notes, reverse=True):
    text, ok = notes[idx]
    after(p[idx], text, ok)

# Feedback page
doc.add_section(WD_SECTION.NEW_PAGE)
h = doc.add_paragraph(style="Heading 1")
h.paragraph_format.space_before = Pt(52)
h.add_run("Tutor feedback · Week 01")

lead = doc.add_paragraph()
r = lead.add_run("Score: 12.5 / 25  ·  Developing C1 control")
r.bold = True; r.font.size = Pt(14); r.font.color.rgb = BLUE

for heading, body in [
    ("What you did well", "You handled the connector exercise confidently (5/5), used a good range of complex structures, and communicated a coherent position in the writing task. Your answers show that you recognise many subjunctive triggers even when the verb form is not yet secure."),
    ("Main pattern to fix", "After de ahí que, por mucho que, a condición de que, and es de esperar que, the following verb normally needs the subjunctive. You often identified the trigger but then supplied an indicative or infinitive form."),
    ("Personalised target for next week", "Subjunctive formation and agreement: practise present-subjunctive endings, irregular stems (sepan, resuelva) and matching the verb to plural subjects (arquitectos → sepan; residentes → puedan)."),
    ("A more natural version of your paragraph", "Yo apoyaría la construcción de un gran parque en el que los vecinos pudieran pasar tiempo y relacionarse. Aunque esta inversión quizá no produjera beneficios visibles a corto plazo, ayudaría a fortalecer la comunidad. Los servicios municipales no pueden llegar a todos los hogares, de ahí que sea imprescindible que los residentes puedan ofrecerse apoyo cuando alguien lo necesite. No obstante, deberían evitarse la tala de árboles y el encarecimiento de las viviendas cercanas."),
]:
    hp = doc.add_paragraph(style="Heading 2"); hp.add_run(heading)
    bp = doc.add_paragraph(body); bp.paragraph_format.space_after = Pt(9)

doc.core_properties.title = "C1 Grammar Clinic Week 01 — Marked"
doc.core_properties.subject = "Tutor corrections and feedback"
doc.core_properties.author = "Palabra Spanish Tutor"
doc.save(OUT)
print(OUT)
