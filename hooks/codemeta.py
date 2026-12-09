"""MkDocs hook: insert the community codes directory built by codemeta2html.

The fragments in codemeta/fragments/ are generated in the private
ccpahc/codemetas repository (scripts/export_website.py) and arrive here by pull
request. A page opts in with front matter:

    codemeta_fragment: fleuron.html

and a `<!-- codemeta-fragment -->` marker where the fragment goes. The fragment
is inserted *after* Markdown rendering, so Markdown can't alter it. The hook also:

- replaces codemeta2html's Font Awesome <i> icons with the Font Awesome SVGs
  bundled with Material for MkDocs (no icon font or extra CSS needed); icons
  renamed in Font Awesome 6 are mapped through ICON_ALIASES
- loads Alpine.js, which drives the directory's filters, on those pages only
"""

import html
import logging
import os
import re

import material
from mkdocs.exceptions import PluginError
from mkdocs.utils import get_relative_url

MARKER = "<!-- codemeta-fragment -->"
ALPINE = "resources/community-codes/alpine.min.js"
ICONS = os.path.join(
    os.path.dirname(material.__file__), "templates", ".icons", "fontawesome"
)
# The title may be single-quoted when it contains double quotes.
ICON_RE = re.compile(
    r'<i class="fa fa-([a-z0-9-]+)"(?: title=(?:"([^"]*)"|\'([^\']*)\'))?\s*>\s*</i>'
)
# codemeta2html uses Font Awesome 4/5 names; Material bundles Font Awesome 6.
ICON_ALIASES = {"cogs": "gears", "home": "house"}

log = logging.getLogger("mkdocs.hooks.codemeta")
_icon_cache = {}


def _icon_svg(name):
    """The SVG for a Font Awesome icon, or "" (with a warning) if Material lacks it.

    Icons are decorative, so a missing one shouldn't stop the site building.
    Add a mapping to ICON_ALIASES when the warning appears.
    """
    if name not in _icon_cache:
        fa6 = ICON_ALIASES.get(name, name)
        for style in ("solid", "regular", "brands"):
            path = os.path.join(ICONS, style, f"{fa6}.svg")
            if os.path.isfile(path):
                with open(path, encoding="utf-8") as f:
                    _icon_cache[name] = f.read().strip()
                break
        else:
            log.warning(
                f"codemeta hook: no Font Awesome icon {name!r} in Material; "
                "dropped it (add it to ICON_ALIASES)"
            )
            _icon_cache[name] = ""
    return _icon_cache[name]


def _replace_icon(match):
    name = match.group(1)
    title = match.group(2) if match.group(2) is not None else match.group(3)
    if title is not None:
        title = html.escape(html.unescape(title), quote=True)
    if not _icon_svg(name):
        return ""
    attrs = f' title="{title}"' if title else ""
    label = f' aria-label="{title}"' if title else ' aria-hidden="true"'
    return f'<span class="twemoji cm2h-icon"{attrs}{label}>{_icon_svg(name)}</span>'


def on_page_content(html, page, config, files):
    name = page.meta.get("codemeta_fragment")
    if not name:
        return html
    root = os.path.dirname(config.config_file_path)
    path = os.path.join(root, "codemeta", "fragments", name)
    if not os.path.isfile(path):
        raise PluginError(f"{page.file.src_path}: codemeta fragment {path} not found")
    if MARKER not in html:
        raise PluginError(f"{page.file.src_path}: marker {MARKER} not found")
    with open(path, encoding="utf-8") as f:
        fragment = ICON_RE.sub(_replace_icon, f.read())
    if "fa fa-" in fragment:
        raise PluginError(
            f"{name}: unrecognised Font Awesome markup left after icon replacement"
        )
    alpine = get_relative_url(ALPINE, page.url)
    script = f'<script defer src="{alpine}"></script>'
    return html.replace(MARKER, fragment + script)
