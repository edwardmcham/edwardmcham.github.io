"""Build the resume PDF from docs/resume.md.

Run from the project folder with .venv active:  python tools/resume_pdf.py

The text comes from docs/resume.md, the contact details from zensical.toml,
and the fonts and layout from tools/resume_pdf.css. Chrome or Edge prints it, and
pypdf sets how the PDF opens. Needs Python 3.11 or later and the packages in
tools/requirements.txt.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import tomllib
from concurrent.futures import ThreadPoolExecutor
from html import escape
from pathlib import Path

import markdown
import segno
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from pypdf import PdfReader, PdfWriter
from pypdf.generic import ArrayObject, BooleanObject, NameObject, TextStringObject

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "docs" / "resume.md"
STYLES = Path(__file__).with_name("resume_pdf.css")
PDF_NAME = "RESUME_EDWARD_McHAM_Senior_Technical_Writer_Documentation_Engineer.pdf"
OUTPUT = ROOT / "docs" / "assets" / PDF_NAME
CHECK_COPY = ROOT.parent / "Resume" / "Resume for ATS checkers.pdf"  # Outside the project
MOON_BOY = ROOT / "docs" / "assets" / "images" / "earth-boy-on-moon.webp"
FONT = os.environ.get("RESUME_FONT") or Path(os.environ.get("WINDIR", "C:/Windows"), "Fonts", "consola.ttf")
MARGIN = 61.2  # Page side margin in points: 0.85in in resume_pdf.css
QR_SIZE = 50  # Points, about 0.7 inch. Smaller codes are harder to scan on paper
HEADER_STARTS_ON = 2  # Page 1 already shows the name and job title. Use 1 for every page
BOTTOM_MARGIN = 46.8  # Points: 0.65in in resume_pdf.css
LINE_SPACINGS = (13, 13.2, 13.4, 13.6, 13.8, 14, 14.2, 14.4, 14.6, 14.8, 15)  # Points to try
MOST_EXTRA = {"heading": 16, "bullet": 1.5}  # Points: the most space to add above each one


def ask_for_pictures():
    """Ask which pictures to include. Return two booleans: moon_boy, qr_code."""
    choices = {
        "M": (True, False),
        "Q": (False, True),
        "N": (False, False),
        "B": (True, True),
    }
    while True:
        try:
            answer = input("Include Moon Boy [M] :: QR Code [Q] :: Neither [N] :: Both (default) [B]: ")
        except EOFError:  # No keyboard to ask, so use the default
            answer = ""
        answer = answer.strip().upper() or "B"
        if answer in choices:
            return choices[answer]
        print("Type M, Q, N, or B, then press Enter.")


def program_folders():
    """Return the folders where Windows installs programs."""
    names = ("ProgramFiles(x86)", "ProgramFiles", "LocalAppData")
    return [os.environ[name] for name in names if os.environ.get(name)]


def find_browser():
    """Return the path of Chrome or Edge."""
    programs = ["Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe"]
    choices = [os.environ.get("RESUME_BROWSER")]
    choices += [Path(folder, program) for program in programs for folder in program_folders()]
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
        "linkedin": next(link for link in links if link.startswith("https://www.linkedin.com/")).rstrip("/"),
    }


def read_resume():
    """Split resume.md into the name, job title, town, and body."""
    text = SOURCE.read_text(encoding="utf-8")
    text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.DOTALL)
    text = re.sub(r"^\{\{.*\}\}$", "", text, flags=re.MULTILINE)
    name = re.search(r"^# (.+)$", text, flags=re.MULTILINE).group(1).strip()
    headline = re.search(r"^\*\*(.+?)(?:\s*\|\s*(.+?))?\*\*\s*$", text, flags=re.MULTILINE)
    if not headline:
        sys.exit("resume.md needs a line like **Job Title | Location** under your name.")
    title, town = headline.groups()  # town is None when there's no location
    body = text[text.index("\n## "):]
    if "{{" in body or "{%" in body:
        sys.exit("resume.md has a macro that the PDF can't show. Remove it and try again.")
    return name, title, town, body


def read_employers():
    """Return the company, college, or issuer under each ### heading, in order."""
    body = read_resume()[3]
    # The first *italic* text under the heading, or "" if there isn't any
    employers = re.findall(r"^### .+\n+(?:\*([^*\s].*?)\*)?", body, flags=re.MULTILINE)
    return [re.sub(r"\[(.+?)\]\(.+?\)", r"\1", employer) for employer in employers]  # Links: keep only the text


def build_html(moon_boy, qr_code):
    """Return the whole resume as one HTML page."""
    picture = f'<img src="{MOON_BOY.as_uri()}" alt="">' if moon_boy else ""
    layout = "pictures" if moon_boy or qr_code else ""  # Class names for resume_pdf.css
    if moon_boy:
        layout += " moon-boy"
    name, title, town, body = read_resume()
    heading = name.upper().replace("MCHAM", "McHAM")
    content = markdown.markdown(body).replace("<li>\n<p>", "<li><p>")  # no gap after the bullet
    # Wrap each job title and everything under it, so resume_pdf.css can keep the job on one page
    content = re.sub(r"<h3>.*?(?=<h[23]>|\Z)", r'<section class="job">\g<0></section>', content, flags=re.DOTALL)
    # Mark the pipes in employer lines, so resume_pdf.css can widen the gaps around them
    content = re.sub(r"(?<=</h3>\n)<p>.*?</p>", lambda line: line[0].replace(" | ", '<span class="pipe"> | </span>'), content)
    contact = {key: escape(value) for key, value in read_contact().items()}
    linkedin = contact["linkedin"].replace("https://www.", "")
    portfolio = contact["site"].replace("https://", "")
    place = f" | Location: {town}" if town else ""
    styles = STYLES.read_text(encoding="utf-8")
    if ".job" not in styles:  # Without this rule, jobs split between pages
        sys.exit("tools/resume_pdf.css is out of date. Replace it with the version that has a .job rule.")
    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <title>RESUME: {name}, {title}</title>
    <style>{styles}</style>
  </head>
  <body>
    <header class="{layout}">
      {picture}
      <h1>{heading}</h1>
      <p class="title">{title}</p>
      <p class="contact">Phone: {contact["phone"]} | Email: <a href="mailto:{contact["email"]}">{contact["email"]}</a>{place}</p>
      <p class="contact">LinkedIn: <a href="{contact["linkedin"]}">{linkedin}</a> | Portfolio: <a href="{contact["site"]}">{portfolio}</a></p>
    </header>
    {content}
  </body>
</html>
"""


class ShapePen(BasePen):
    """Turn a letter into PDF drawing commands: m = move, l = line, c = curve, h = close."""

    def __init__(self, glyphs):
        super().__init__(glyphs)
        self.shapes = []

    def add(self, command, *points):
        numbers = [f"{number:.1f}" for point in points for number in point]
        self.shapes.append(" ".join([*numbers, command]))

    def _moveTo(self, point):
        self.add("m", point)

    def _lineTo(self, point):
        self.add("l", point)

    def _curveToOne(self, *points):
        self.add("c", *points)

    def _closePath(self):
        self.add("h")


def draw(font, text, size, x, y, align):
    """Return commands that draw the text as shapes, so an ATS finds nothing to read."""
    glyphs = font.getGlyphSet()
    letters = [glyphs[font.getBestCmap()[ord(character)]] for character in text]
    scale = size / font["head"].unitsPerEm
    x -= sum(letter.width for letter in letters) * scale * {"left": 0, "center": 0.5, "right": 1}[align]
    commands = []
    for letter in letters:
        pen = ShapePen(glyphs)
        letter.draw(pen)
        if pen.shapes:
            commands.append(f"q {scale:.6f} 0 0 {scale:.6f} {x:.2f} {y} cm {' '.join(pen.shapes)} f Q")
        x += letter.width * scale
    return commands


def draw_qr_code(address, size, right, top):
    """Return commands that draw a QR code as small blue squares."""
    rows = list(segno.make(address, error="m").matrix)
    square = size / len(rows)
    commands = ["q 0.122 0.286 0.49 rg"]  # The blue in resume_pdf.css
    for down, row in enumerate(rows):
        for across, filled in enumerate(row):
            if filled:
                x = right - size + across * square
                y = top - (down + 1) * square
                # Slightly oversized, so no white hairlines show between squares
                commands.append(f"{x:.2f} {y:.2f} {square + 0.03:.2f} {square + 0.03:.2f} re")
    return [*commands, "f Q"]


def add_header_and_footer(pdf, title, qr_code):
    """Draw the QR code on page 1 if wanted, a title on later pages, and a page number on each."""
    font = TTFont(FONT)
    for number, page in enumerate(pdf.pages, start=1):
        width, height = float(page.mediabox.width), float(page.mediabox.height)
        shapes = draw(font, str(number), 9, width / 2, 24, "center")
        if number == 1 and qr_code:
            shapes += draw_qr_code(read_contact()["site"], QR_SIZE, width - MARGIN, height - 30)
        if number >= HEADER_STARTS_ON:
            if number % 2:  # Odd pages are on the right, like in a book
                shapes += draw(font, title, 8, width - MARGIN, height - 30, "right")
            else:
                shapes += draw(font, title, 8, MARGIN, height - 30, "left")
            # A thin line under the title: 0.25 G is dark gray, 0.25 w is the thickness
            shapes.append(f"0.25 G 0.25 w {MARGIN} {height - 36} m {width - MARGIN} {height - 36} l S")
        # "Artifact" tells screen readers to skip these shapes. 0.25 g is dark gray.
        extras = "\n".join(["/Artifact <</Type /Pagination>> BDC q 0.25 g", *shapes, "Q EMC"])
        content = page.get_contents()
        content.set_data(b"q\n" + content.get_data() + b"\nQ\n" + extras.encode())
        page.replace_contents(content)
        page.compress_content_streams()


def finish_pdf(draft, qr_code):
    """Set how the PDF opens, then save it in docs/assets."""
    pdf = PdfWriter(clone_from=draft)
    pdf.pdf_header = "%PDF-1.7"  # Two-page views need PDF 1.5 or later
    pdf.page_layout = "/TwoPageRight"  # Two pages side by side, with page 1 alone like a cover
    pdf.page_mode = "/UseOutlines"  # Bookmarks panel open
    first_page = pdf.pages[0].indirect_reference
    pdf.root_object[NameObject("/OpenAction")] = ArrayObject([first_page, NameObject("/Fit")])  # Fit Page
    pdf.create_viewer_preferences()
    pdf.viewer_preferences[NameObject("/DisplayDocTitle")] = BooleanObject(True)
    name, title = read_resume()[:2]
    pdf.add_metadata({"/Author": name})
    outline = pdf.root_object["/Outlines"]
    first_bookmark = outline["/First"].get_object()
    heading = first_bookmark["/Title"]  # EDWARD McHAM
    first_bookmark[NameObject("/Title")] = TextStringObject(f"RESUME: {heading}, {title}")
    # Put sections in capitals. Chrome's bookmarks are already expanded, so they stay open.
    employers = iter(read_employers())
    section = first_bookmark.get("/First")
    while section:
        section = section.get_object()
        section[NameObject("/Title")] = TextStringObject(section["/Title"].upper())
        # Add the company, college, or issuer to each bookmark under this section
        job = section.get("/First")
        while job:
            job = job.get_object()
            employer = next(employers, "")
            if employer:
                job[NameObject("/Title")] = TextStringObject(f"{job['/Title']}, {employer}")
            job = job.get("/Next")
        section = section.get("/Next")
    add_header_and_footer(pdf, f"RESUME: {name}, {title}", qr_code)
    pdf.write(OUTPUT)


def open_pdf():
    """Open a copy of the PDF in the first app found: Reader, Acrobat, Edge, then Chrome."""
    programs = [
        "Adobe/*/Reader/AcroRd32.exe",  # Reader (32-bit)
        "Adobe/*/Acrobat/Acrobat.exe",  # Acrobat, or Reader (64-bit)
        "Microsoft/Edge/Application/msedge.exe",
        "Google/Chrome/Application/chrome.exe",
    ]
    # Open a copy, because Acrobat locks the file it opens and would block the next build
    previews = Path(tempfile.gettempdir(), "resume-previews")
    shutil.rmtree(previews, ignore_errors=True)  # Old copies, except any still open
    previews.mkdir(exist_ok=True)
    preview = previews / f"Resume {time.strftime('%H-%M-%S')}.pdf"
    shutil.copyfile(OUTPUT, preview)
    for program in programs:
        for folder in program_folders():
            for app in Path(folder).glob(program):
                subprocess.Popen([app, preview], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                print(f"Opened it in {app.name}")
                return
    print("Reader, Acrobat, Edge and Chrome were not found. Open the PDF yourself.")


def print_draft(browser, html, folder, spacing):
    """Print the page to a PDF with this line spacing. Return the PDF's path."""
    folder = tempfile.mkdtemp(dir=folder)
    page = Path(folder, "resume.html")
    draft = Path(folder, "resume.pdf")
    rule = f"body {{ line-height: {spacing}pt; }}"  # Comes last, so it overrides resume_pdf.css
    page.write_text(html.replace("</style>", f"{rule}</style>"), encoding="utf-8")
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
    return draft


def measure_gaps(draft):
    """Return the empty space at the bottom of each page, in points."""
    gaps = []
    for page in PdfReader(draft).pages:
        heights = []

        def save_height(text, cm, tm, font, size):
            if text.strip():
                heights.append(tm[4] * cm[1] + tm[5] * cm[3] + cm[5])  # Up from the page's bottom edge

        page.extract_text(visitor_text=save_height)
        gaps.append(min(heights) - BOTTOM_MARGIN)
    return gaps


def find_heading_pages(draft):
    """Return the page number of each heading, in order. The bookmarks list them all."""
    pdf = PdfReader(draft)

    def walk(bookmarks):
        for item in bookmarks:
            if isinstance(item, list):
                yield from walk(item)
            else:
                yield pdf.get_destination_page_number(item)

    return list(walk(pdf.outline))


def spread_out(html, draft):
    """Fill the gap on every page but the last by adding space above headings and bullets.

    Return the new HTML and the biggest gap that's still left.
    """
    gaps = measure_gaps(draft)
    heading_pages = iter(find_heading_pages(draft))
    page = next(heading_pages)  # The first heading is the name
    spots = [[] for _ in gaps]  # For each page: where space can go, and the most it can take
    # Find section headings, job titles, and every bullet that follows another bullet
    for match in re.finditer(r'(</h2>\s*<section class="job">)?<h[23](?=>)|</li>\s*<li(?=>)', html):
        if match.group().endswith("<li"):
            spots[page].append((match.end(), MOST_EXTRA["bullet"]))
            continue
        page_before, page = page, next(heading_pages)
        # Skip a heading at the top of a page, and a job title right under a section heading
        if page == page_before and not match.group(1):
            spots[page].append((match.end(), MOST_EXTRA["heading"]))
    left = [0]
    extras = {}
    for gap, places in zip(gaps[:-1], spots):
        gap = max(gap - 5, 0)  # 5 leaves room for the tails of letters like g
        room = sum(most for _, most in places)
        share = min(gap / room, 1) if room else 0
        left.append(gap - share * room)
        extras.update({position: most * share for position, most in places})
    for position in sorted(extras, reverse=True):  # From the end, so earlier positions stay correct
        html = f'{html[:position]} style="--extra: {extras[position]:.2f}pt"{html[position:]}'
    return html, max(left)


def fit_pages(browser, html, folder):
    """Find the line spacing that fills the pages best, then spread out the jobs. Return the PDF's path."""

    def try_spacing(spacing):
        draft = print_draft(browser, html, folder, spacing)
        gaps = measure_gaps(draft)
        fuller, left = spread_out(html, draft)
        # Best: fewest pages, then under one line left over, then the least space to add
        return len(gaps), max(left, 14), max(gaps[:-1], default=0), spacing, draft, fuller

    with ThreadPoolExecutor(4) as pool:  # Print four at a time
        spacing, draft, fuller = min(pool.map(try_spacing, LINE_SPACINGS))[3:]
    final = print_draft(browser, fuller, folder, spacing)
    if find_heading_pages(final) != find_heading_pages(draft):  # The extra space moved a job
        final = draft
    gap = max(measure_gaps(final)[:-1], default=0)
    print(f"Line spacing: {spacing} pt. Biggest gap before the last page: {gap / 72:.1f} in")
    return final


def save_check_copy(browser, html, folder):
    """Save a copy on one long page, for testing how a resume parser sorts the text.

    OpenResume joins the last line of each page to the first line of the next.
    """
    html = html.replace("</style>", "@page { size: 8.5in 40in; }</style>")
    CHECK_COPY.parent.mkdir(exist_ok=True)
    shutil.copyfile(print_draft(browser, html, folder, 14), CHECK_COPY)
    print(f"Saved {CHECK_COPY}")


def main():
    browser = find_browser()
    moon_boy, qr_code = ask_for_pictures()
    print("Fitting the pages...")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        html = build_html(moon_boy, qr_code)
        draft = fit_pages(browser, html, folder)
        try:
            finish_pdf(draft, qr_code)
            save_check_copy(browser, html, folder)
        except PermissionError:
            sys.exit("The old PDF is open. Close it, then try again.")
    print(f"Saved {OUTPUT.relative_to(ROOT)}")
    if sys.platform == "win32":
        open_pdf()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit("\nStopped.")
