"""Build the resume PDF from docs/resume.md.

Run from the project folder with .venv active:  python tools/resume_pdf.py

The text comes from docs/resume.md, the contact details from zensical.toml,
and the fonts and layout from tools/resume_pdf.css. Chrome or Edge prints it, and
pypdf sets how the PDF opens. Needs Python 3.11 or later and pypdf.
"""

import os
import re
import subprocess
import sys
import tempfile
import tomllib
from html import escape
from pathlib import Path

import markdown
from pypdf import PdfWriter
from pypdf.generic import ArrayObject, BooleanObject, NameObject, TextStringObject

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "docs" / "resume.md"
STYLES = Path(__file__).with_name("resume_pdf.css")
PDF_NAME = "RESUME_EDWARD_McHAM_Senior_Technical_Writer_Documentation_Engineer.pdf"
OUTPUT = ROOT / "docs" / "assets" / PDF_NAME


def find_browser():
    """Return the path of Chrome or Edge."""
    folders = [os.environ.get(name) for name in ("ProgramFiles(x86)", "ProgramFiles", "LocalAppData")]
    programs = ["Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe"]
    choices = [os.environ.get("RESUME_BROWSER")]
    choices += [Path(folder, program) for program in programs for folder in folders if folder]
    for choice in choices:
        if choice and Path(choice).is_file():
            return str(choice)
    sys.exit("Chrome or Edge was not found.")


def read_contact():
    """Return the site address, email, phone, and LinkedIn link from zensical.toml."""
    project = tomllib.loads((ROOT / "zensical.toml").read_text(encoding="utf-8"))["project"]
    links = [item.get("link", "") for item in project["extra"]["social"]]
    digits = re.sub(r"\D", "", next(link for link in links if link.startswith("tel:")))[-10:]
    return {
        "site": project["site_url"].rstrip("/"),
        "email": project["extra"]["site_author_email"],
        "phone": f"({digits[:3]}) {digits[3:6]}-{digits[6:]}",
        "linkedin": next(link for link in links if "linkedin.com" in link).rstrip("/"),
    }


def read_resume():
    """Split resume.md into the name, job title, town, and body."""
    text = SOURCE.read_text(encoding="utf-8")
    text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.DOTALL)
    text = re.sub(r"^\{\{.*\}\}$", "", text, flags=re.MULTILINE)
    name = re.search(r"^# (.+)$", text, flags=re.MULTILINE).group(1).strip()
    title, town = re.search(r"^\*\*(.+?) \| (.+?)\*\*$", text, flags=re.MULTILINE).groups()
    body = text[text.index("\n## "):]
    if "{{" in body or "{%" in body:
        sys.exit("resume.md has a macro that the PDF can't show. Remove it and try again.")
    return name.upper().replace("MCHAM", "McHAM"), title, town, body


def build_html():
    """Return the whole resume as one HTML page."""
    name, title, town, body = read_resume()
    contact = {key: escape(value) for key, value in read_contact().items()}
    linkedin = contact["linkedin"].replace("https://www.", "")
    styles = STYLES.read_text(encoding="utf-8")
    for key, value in {"NAME": name, "TITLE": title, "EMAIL": contact["email"], "PHONE": contact["phone"]}.items():
        styles = styles.replace(f"[{key}]", value)
    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <title>{name}, {title}</title>
    <style>{styles}</style>
  </head>
  <body>
    <header>
      <h1>{name} <span class="bar">|</span> <span class="title">{title}</span></h1>
      <p class="contact">
        <a href="mailto:{contact["email"]}">{contact["email"]}</a>
        <span>|</span> <span>{town}</span>
        <span>|</span> <span>{contact["phone"]}</span>
        <span>|</span> <a href="{contact["linkedin"]}">{linkedin}</a>
      </p>
    </header>
    <h2>Portfolio</h2>
    <p class="portfolio"><a href="{contact["site"]}">{contact["site"]}</a></p>
    {markdown.markdown(body)}
  </body>
</html>
"""


def finish_pdf(draft):
    """Set how the PDF opens, then save it in docs/assets."""
    pdf = PdfWriter(clone_from=draft)
    pdf.pdf_header = "%PDF-1.7"  # Two-page views need PDF 1.5 or later
    pdf.page_layout = "/TwoPageRight"  # Two pages side by side, with page 1 alone like a cover
    pdf.page_mode = "/UseOutlines"  # Bookmarks panel open
    first_page = pdf.pages[0].indirect_reference
    pdf.root_object[NameObject("/OpenAction")] = ArrayObject([first_page, NameObject("/Fit")])  # Fit Page
    pdf.create_viewer_preferences()
    pdf.viewer_preferences[NameObject("/DisplayDocTitle")] = BooleanObject(True)
    name = read_resume()[0]
    pdf.add_metadata({"/Author": name})
    first_bookmark = pdf.root_object["/Outlines"]["/First"].get_object()
    first_bookmark[NameObject("/Title")] = TextStringObject(name)
    pdf.write(OUTPUT)


def main():
    browser = find_browser()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        page = Path(folder, "resume.html")
        draft = Path(folder, "resume.pdf")
        page.write_text(build_html(), encoding="utf-8")
        command = [
            browser,
            "--headless",
            "--disable-gpu",
            "--no-first-run",
            "--no-pdf-header-footer",
            "--generate-pdf-document-outline",
            f"--user-data-dir={Path(folder, 'profile')}",
            f"--print-to-pdf={draft}",
            page.as_uri(),
        ]
        subprocess.run(command, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
        if not draft.is_file():
            sys.exit("The browser didn't make a PDF. Close Chrome and Edge, then try again.")
        try:
            finish_pdf(draft)
        except PermissionError:
            sys.exit("The old PDF is open. Close it, then try again.")
    print(f"Saved {OUTPUT.relative_to(ROOT)}")
    if sys.platform == "win32":
        os.startfile(OUTPUT)  # Open it in the default PDF app

if __name__ == "__main__":
    main()
