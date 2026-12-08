"""MkDocs hook: insert the community codes directory built by codemeta2html.

The fragments in codemeta/fragments/ are generated in the private
ccpahc/codemetas repository (scripts/export_website.py) and arrive here by pull
request. A page opts in with front matter:

    codemeta_fragment: fleuron.html

and a `<!-- codemeta-fragment -->` marker where the fragment goes. The fragment
is inserted *after* Markdown rendering, so Markdown can't alter it. The hook also:

- replaces codemeta2html's Font Awesome <i> icons with the Font Awesome SVGs
  bundled with Material for MkDocs (no icon font or extra CSS needed)
- loads Alpine.js, which drives the directory's filters, on those pages only
"""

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
ICON_RE = re.compile(r'<i class="fa fa-([a-z0-9-]+)"(?: title="([^"]*)")?\s*>\s*</i>')

_icon_cache = {}


def _icon_svg(name):
    if name not in _icon_cache:
        for style in ("solid", "regular", "brands"):
            path = os.path.join(ICONS, style, f"{name}.svg")
            if os.path.isfile(path):
                with open(path, encoding="utf-8") as f:
                    _icon_cache[name] = f.read().strip()
                break
        else:
            raise PluginError(
                f"codemeta hook: no Font Awesome icon named {name!r} in Material"
            )
    return _icon_cache[name]


def _replace_icon(match):
    name, title = match.group(1), match.group(2)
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
