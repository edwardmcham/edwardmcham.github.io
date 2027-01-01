"""
main.py — Zensical Macros module.

Zensical's Macros extension lets any Markdown page call a Python
function by name using {{ function_name() }}. Whatever the function
returns is inserted directly into the page at that spot.

Zensical finds and calls define_env(env) automatically on every build —
nothing here is called manually. Every function a page is allowed to
use must be registered inside it with the @env.macro decorator.
"""

import os
import re
import glob
from datetime import datetime
import yaml
import zensical_ui

# "New post" badge after a post or card title. Every one starts out
# hidden, with its date in data-date. js/new-badges.js shows it for
# 14 days after that time. Uses the actual MDI "new-box" glyph inline
# (same pattern as every other icon in this file) rather than the
# :material-new-box: shortcode — macro output is raw HTML dropped into
# the page, so it bypasses markdown's emoji-shortcode processing and
# the shortcode text would render literally instead of as an icon.
# Styled/colored per theme via the .new-badge class in css/blog.css.
# Source: Pictogrammers Material Design Icons, "new-box".
NEW_POST_BADGE = (
    '<span class="new-badge" role="img" aria-label="New" data-date="{date}" hidden>'
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="1em" height="1em" fill="currentColor">'
    '<path d="M20,4C21.11,4 22,4.89 22,6V18C22,19.11 21.11,20 20,20H4C2.89,20 2,19.11 2,18V6C2,4.89 2.89,4 4,4H20'
    'M8.5,15V9H7.25V12.5L4.75,9H3.5V15H4.75V11.5L7.3,15H8.5'
    'M13.5,10.26V9H9.5V15H13.5V13.75H11V12.64H13.5V11.38H11V10.26H13.5'
    'M20.5,14V9H19.25V13.5H18.13V10H16.88V13.5H15.75V9H14.5V14A1,1 0 0,0 15.5,15H19.5A1,1 0 0,0 20.5,14Z" />'
    '</svg>'
    '</span>'
)

def define_env(env):
    """Required entry point Zensical looks for by name."""

    docs_dir = env.conf.get("docs_dir", "docs")

    @env.macro
    def social_icons():
        """
        Build the row of contact/social icons shown at the top of the
        home and resume pages, from the same [[project.extra.social]]
        list in zensical.toml that the site footer already reads.

        Email is a special case: its link is rebuilt from
        site_author_email instead of the array's own `link` field, so
        the address only ever needs to change in one place. See
        overrides/partials/social.html for the matching footer logic.
        """
        extra = env.conf.get("extra", {})
        social = extra.get("social", [])
        email = extra.get("site_author_email", "")

        parts = []
        for entry in social:
            icon = entry["icon"].replace("/", "-")

            if "envelope" in entry["icon"]:
                link = "mailto:" + email
            else:
                link = entry["link"]

            parts.append('[:{}:]({} "{}"){{ data-goatcounter-click="{}" }}'.format(icon, link, entry["name"], entry["count"]))
            
        return '<span class="social-icons">\n' + "\n".join(parts) + "\n</span>"

    @env.macro
    def social_icons_html():
        """
        Same icon row as social_icons(), returned as finished HTML.

        social_icons() returns Markdown, which Zensical leaves as plain
        text inside a raw HTML block such as the home page hero. This
        version reads each icon's SVG from Zensical's own icon folder,
        so it works anywhere, at any indentation.
        """
        extra = env.conf.get("extra", {})
        icons_dir = os.path.join(os.path.dirname(zensical_ui.__file__), "templates", ".icons")

        parts = []
        for entry in extra.get("social", []):
            if "file-pdf" in entry["icon"]:
                continue  # the Resume button already links to the PDF
            if "envelope" in entry["icon"]:
                link = "mailto:" + extra.get("site_author_email", "")
            else:
                link = entry["link"]

            with open(os.path.join(icons_dir, entry["icon"] + ".svg"), encoding="utf-8") as f:
                svg = f.read()

            parts.append(
                '<a href="{link}" title="{name}" aria-label="{name}" data-goatcounter-click="{count}">'
                '<span class="twemoji" aria-hidden="true">{svg}</span></a>'.format(
                    link=link, name=entry["name"], svg=svg, count=entry["count"]
                )
            )

        return '<span class="social-icons">' + "".join(parts) + "</span>"

    @env.macro
    def icon_svg(name):
        """
        Return one of Zensical's own icons as SVG, for use inside raw
        HTML, for example {{ icon_svg("lucide/hammer") }}.
        """
        icons_dir = os.path.join(os.path.dirname(zensical_ui.__file__), "templates", ".icons")
        with open(os.path.join(icons_dir, name + ".svg"), encoding="utf-8") as f:
            return '<span class="card-c__icon" aria-hidden="true">' + f.read() + "</span>"

    # -----------------------------------------------------------------
    # Icon file cache — used by recent_posts().
    # -----------------------------------------------------------------
    _icon_cache = {}

    # -----------------------------------------------------------------
    # Portfolio cards on the home page. The Portfolio page itself comes
    # from the second blog plugin in zensical.toml. This macro works
    # like recent_posts(): it reads docs/portfolio/posts, newest first.
    #
    # Required in each file: title, date, description, type, tools, and
    # either image, or status + icon.
    # Optional: pin (true keeps it first) and outputs (name + url pairs).
    # -----------------------------------------------------------------
    def _get_projects():
        """Read every project in docs/portfolio/posts, pinned ones first."""
        projects = []
        for path in glob.glob(os.path.join(docs_dir, "portfolio", "posts", "*.md")):
            project, _ = _read_frontmatter(path)

            missing = [key for key in ("title", "date", "description", "type", "tools") if not project.get(key)]
            if "image" not in project and "status" not in project:
                missing.append("image or status")
            if "status" in project and "icon" not in project:
                missing.append("icon")
            if missing:
                print(f"SKIPPED {path}: add {', '.join(missing)}")
                continue
                    
            project["date"] = datetime.fromisoformat(str(project["date"]))
            project["rel"] = os.path.relpath(path, docs_dir).replace("\\", "/")
            projects.append(project)

        # The oldest project sets how each tool name is spelled
        spelling = {}
        for project in sorted(projects, key=lambda p: p["date"]):
            for tool in project["tools"]:
                first = spelling.setdefault(tool.lower(), tool)
                if tool != first:
                    print(f'CHECK TOOL "{tool}" in {project["rel"]}: an older project uses "{first}"')

        projects.sort(key=lambda p: (p.get("pin", False), p["date"]), reverse=True)
        return projects

    @env.macro
    def portfolio_cards(count=4):
        """Build the home page's cards for the first few projects."""
        html = []
        for project in _get_projects()[:count]:
            if "status" in project:
                status = project["status"].title()  # "in progress" becomes "In Progress"
                name = status.lower().replace(" ", "-")
                badge = f'<span class="status-badge status-badge--{name}">{icon_svg(project["icon"])}{status}</span>'
            else:
                badge = NEW_POST_BADGE.format(date=project["date"].isoformat())

            if "image" in project:
                top = f'<img src="{project["image"]}" alt="" loading="lazy">'
            else:
                top = f'<div class="card-c__soon">{icon_svg(project["icon"])}</div>'

            links = ""
            for output in project.get("outputs", []):
                links += f'<a href="{output["url"]}" data-goatcounter-click="sample/{project["title"]}/{output["name"]}">{output["name"]}</a>\n'
            if links:
                links = f'<p class="project-links">{links}</p>'

            html.append(f"""
              <article class="card-c">
                {badge}
                {top}
                <div class="card-c__body">
                  <h2><a href="{project["rel"]}">{project["title"]}</a></h2>
                  <p>{project["description"]}</p>
                  {links}
                </div>
              </article>""")
        return "".join(html)

    def _read_icon(name):
        """Read one .svg file from docs/assets/icons/ once, cache it."""
        if name not in _icon_cache:
            path = os.path.join(docs_dir, "assets", "icons", name + ".svg")
            with open(path, encoding="utf-8") as f:
                _icon_cache[name] = f.read()
        return _icon_cache[name]

    def _read_frontmatter(path):
        """
        Read a Markdown file and split its front matter (the
        --- ... --- block at the top) from the rest of the content.
        Returns a dictionary of the front matter fields, and the
        remaining body text.
        """
        text = open(path, encoding="utf-8").read()
        if text.startswith("---"):
            parts = text.split("---", 2)
            if len(parts) >= 3:
                meta = yaml.safe_load(parts[1]) or {}
                return meta, parts[2]
        return {}, text

    def _strip_markdown(text):
        """Roughly strip Markdown formatting for a plain-text excerpt."""
        text = re.sub(r'<!--.*?-->', '', text, flags=re.DOTALL)  # HTML comments, such as the blog's "more" marker
        text = re.sub(r'\{\{.*?\}\}', '', text)  # strip Jinja macro calls
        text = re.sub(r'!\[([^\]]*)\]\([^)]+\)', '', text)  # omit Markdown images entirely (must run before the link regex below)
        text = re.sub(r':[a-z0-9_-]+:', '', text)  # omit Material/emoji icon shortcodes, e.g. :material-play-circle:
        text = re.sub(r'\[([^\]]*)\]\([^)]+\)', r'\1', text)  # links -> visible text (also matches empty-label links like [](url "title"))
        text = re.sub(r'[*_`#>]', '', text)
        return re.sub(r'\s+', ' ', text).strip()

    def _get_all_posts():
        """
        Scan docs/blog for every post with front matter title/date,
        sorted newest-first. Used by recent_posts().
        """
        blog_dir = os.path.join(docs_dir, "blog", "posts")
        files = glob.glob(os.path.join(blog_dir, "**", "*.md"), recursive=True)

        posts = []
        for f in files:
            meta, body = _read_frontmatter(f)
            if not meta.get("date"):
                continue

            date_value = meta["date"]
            post_date = date_value if isinstance(date_value, datetime) else datetime.fromisoformat(str(date_value))
            excerpt = _strip_markdown(body)[:140].rstrip() + "…"
            rel = os.path.relpath(f, docs_dir).replace("\\", "/")

            posts.append({"title": meta.get("title", "Untitled"), "date": post_date, "rel": rel, "excerpt": excerpt})

        posts.sort(key=lambda p: p["date"], reverse=True)
        return posts

    @env.macro
    def recent_posts(count=5):
        """
        Return an HTML list of the most recent `count` posts, each
        with an icon, title, date/time, and excerpt. Ends with a
        right-aligned "More »" link to the Blog page, using the same
        newspaper icon as the Blog nav tab. Home page always sits at
        the site root, so plain relative hrefs are safe here.

        Uses front matter `date`, never file mtime — GitHub Actions
        resets every file's timestamp on each checkout.
        """
        posts = _get_all_posts()
        icon_svg = _read_icon("newspaper")

        items = []
        for p in posts[:count]:
            date_str = p["date"].strftime("%d-%b-%Y | %H:%M:%S").upper()
            badge = NEW_POST_BADGE.format(date=p["date"].isoformat())

            items.append(
                '<li><div class="post-header"><span class="post-icon">{icon}</span>'
                '<a href="{url}" class="post-title">{title}</a>{badge}</div>'
                '<span class="post-date">{date}</span>'
                '<p class="post-excerpt">{excerpt}</p></li>'.format(
                    icon=icon_svg, url=p["rel"], title=p["title"], date=date_str,
                    excerpt=p["excerpt"], badge=badge
                )
            )

        list_html = '<ul class="recent-posts">\n' + "\n".join(items) + "\n</ul>"

        more_link = (
            '<p class="recent-posts-more">'
            '<a href="blog/index.md"><span class="post-icon-inline">{icon}</span>More »</a>'
            '</p>'
        ).format(icon=icon_svg)

        return list_html + "\n" + more_link