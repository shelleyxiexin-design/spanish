#!/usr/bin/env python3
"""Cloud runner for the Spanish Tutor scheduled emails."""

from __future__ import annotations

import html
import os
import smtplib
import sys
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path
from zoneinfo import ZoneInfo

from openai import OpenAI


HKT = ZoneInfo("Asia/Hong_Kong")
MODEL = os.getenv("OPENAI_MODEL", "gpt-5.4")


def required(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing required secret: {name}")
    return value


def send_email(subject: str, body: str, *, html_body: bool = True, attachment: Path | None = None) -> None:
    sender = required("GMAIL_ADDRESS")
    recipient = os.getenv("EMAIL_TO", sender)
    message = EmailMessage()
    message["From"] = sender
    message["To"] = recipient
    message["Subject"] = subject
    if html_body:
        message.set_content("This message contains HTML. Please view it in an HTML-capable email client.")
        message.add_alternative(body, subtype="html")
    else:
        message.set_content(body)
    if attachment:
        message.add_attachment(
            attachment.read_bytes(),
            maintype="application",
            subtype="vnd.openxmlformats-officedocument.wordprocessingml.document",
            filename=attachment.name,
        )
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=30) as smtp:
        smtp.login(sender, required("GMAIL_APP_PASSWORD"))
        smtp.send_message(message)


def ask(prompt: str, *, web_search: bool = False) -> str:
    client = OpenAI(api_key=required("OPENAI_API_KEY"))
    response = client.responses.create(
        model=MODEL,
        tools=[{"type": "web_search"}] if web_search else [],
        input=prompt,
    )
    return response.output_text


def listening() -> None:
    subject = "Spanish listening practice — Señales de vida"
    body = """
    <html><body style="font-family:Arial,sans-serif;line-height:1.55;max-width:680px">
      <h2>15-minute Spanish listening practice</h2>
      <p>Listen to Radio Ambulante’s narrative story <strong>Señales de vida</strong>.</p>
      <ol>
        <li>Listen for 10 minutes without reading.</li>
        <li>Replay a difficult 5-minute section while following the transcript.</li>
      </ol>
      <p><a href="https://podtrac.com/pts/redirect.mp3/traffic.omny.fm/d/clips/e73c998e-6e60-432f-8610-ae210140c5b1/b3c9b6e7-72ba-45c4-aff9-b1e7012d213b/412bce96-9714-4947-89ed-b3a6010caa93/audio.mp3">Direct MP3 audio</a></p>
      <p><a href="https://radioambulante.org/transcripcion/senales-de-vida-transcripcion">Full Spanish transcript</a></p>
      <p><a href="https://radioambulante.org/audio/senales-de-vida">Official episode page</a></p>
    </body></html>
    """
    send_email(subject, body)


def reading() -> None:
    today = datetime.now(HKT).date().isoformat()
    prompt = f"""
Today is {today}. Find one current, authentic Spanish-language article suitable for C1 reading from a reputable identifiable publisher. Do not reproduce the full article. Return a self-contained HTML email only, with inline styling and working links. Include the article title, publisher, publication date, direct original link, a quick-reference explanation of difficult phrases, concise comprehension questions, a 150–200 word Spanish writing prompt, and instructions to write a short Spanish summary and note five reusable expressions. Verify the direct link using web search. Do not use markdown fences.
"""
    body = ask(prompt, web_search=True)
    send_email(f"Spanish weekend reading — {today}", body)


def grammar() -> None:
    from docx import Document
    from docx.shared import Pt

    today = datetime.now(HKT).date().isoformat()
    prompt = f"""
Create a new C1-level, theme-based Spanish grammar clinic for {today}, designed to take about 20 minutes. Focus first on la voz media: uses of se with spontaneous or internally caused changes, affected subjects, lexical middle constructions, and contrasts with reflexive, passive, passive-se, impersonal-se, and accidental-se structures. Include contextual classification and reformulation tasks rather than terminology alone. Mix controlled practice, reformulation or error correction, and a short production task. Do not include an answer key. Return plain text with a clear title and section headings; do not use tables or markdown fences.
"""
    content = ask(prompt)
    document = Document()
    styles = document.styles
    styles["Normal"].font.name = "Calibri"
    styles["Normal"].font.size = Pt(11)
    lines = [line.strip() for line in content.splitlines()]
    for index, line in enumerate(lines):
        if not line:
            continue
        if index == 0:
            document.add_heading(line.lstrip("# "), 0)
        elif line.startswith(("#", "SECCIÓN", "Sección", "PARTE", "Parte")):
            document.add_heading(line.lstrip("# "), 1)
        else:
            document.add_paragraph(line)
    output = Path(f"C1_Grammar_Clinic_{today}.docx")
    document.save(output)
    body = (
        "<html><body style='font-family:Arial,sans-serif;line-height:1.5'>"
        "<p>Your weekly C1 Spanish grammar clinic is attached.</p>"
        "<p>Complete it and return the document for detailed correction covering accuracy, "
        "naturalness, register, and one personalised target for the following week.</p>"
        "</body></html>"
    )
    send_email(f"Weekly C1 Spanish grammar clinic — {today}", body, attachment=output)


TASKS = {"listening": listening, "reading": reading, "grammar": grammar}


if __name__ == "__main__":
    task = sys.argv[1] if len(sys.argv) > 1 else ""
    if task not in TASKS:
        raise SystemExit(f"Usage: {sys.argv[0]} [{'|'.join(TASKS)}]")
    TASKS[task]()

