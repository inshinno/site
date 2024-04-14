import os
import re
from email.utils import formatdate

from catalog.dispatch import DispatchRecord
from handler.response import error, redirect, static_data, static_file
from handler.staticroot import root_assets
from handler.template import _template
from markdown_it import MarkdownIt
from mdit_py_plugins.front_matter.index import front_matter_plugin


retro_root_assets = root_assets / 'static/retro'


whatever_parser = MarkdownIt('commonmark')
whatever_parser.use(front_matter_plugin)

html_matcher = re.compile(
    r'(?:<[Hh][Tt][Mm][Ll](?:\s.*?)?>)(.*?)(?:</[Hh][Tt][Mm][Ll]>|$)', re.S
)
html_attr_matcher = re.compile(
    r'(?:<[Hh][Tt][Mm][Ll])(\s.*?)(?:>)', re.S
)
lang_matcher = re.compile(
    r'\s+[Ll][Aa][Nn][Gg]=', re.S
)
head_matcher = re.compile(
    r'(?:<[Hh][Ee][Aa][Dd](?:\s.*?)?>)(.*?)(?:</[Hh][Ee][Aa][Dd]>|<[Bb][Oo][Dd][Yy].*?>|$)', re.S
)
head_rest_matcher = re.compile(
    r'(?:</[Hh][Ee][Aa][Dd]>)(.*?)(?:</[Bb][Oo][Dd][Yy]>|</[Hh][Tt][Mm][Ll]>|$)', re.S
)
body_matcher = re.compile(
    r'(?:<[Bb][Oo][Dd][Yy])((?:\s.*?)?)(?:>)(.*?)(?:</[Bb][Oo][Dd][Yy]>|</[Hh][Tt][Mm][Ll]>|$)', re.S
)


def handle_documents(d: DispatchRecord):
    real_dirfile = d.real_layer_dir / d.rest_dirfile

    is_dir = real_dirfile.is_dir()

    if is_dir != d.is_dir_request:
        return redirect(d.layer_path / d.rest_dirfile, is_dir, d.request)

    if is_dir:
        real_dirfile = real_dirfile / 'index.htm'

    if real_dirfile.suffix in ['.htm', '.html']:
        if not real_dirfile.exists():
            real_dirfile = real_dirfile.with_suffix('.md')

    if not real_dirfile.exists():
        real_dirfile = retro_root_assets / d.rest_dirfile
        if not real_dirfile.exists():
            return error(404)

    html = ''

    if real_dirfile.suffix in ['.md']:
        with real_dirfile.open('r', encoding='latin-1') as file:
            html = file.read()
        html = whatever_parser.render(html)
        html = _template(
            'c/doc/mdretro-raw.jinja',
            title=real_dirfile.stem,
            article=html
        )

    elif real_dirfile.suffix in ['.htm', '.html']:
        with real_dirfile.open('r', encoding='latin-1') as file:
            html = file.read()

    elif real_dirfile.suffix in ['.js']:
        # for Mozilla 3 compatibility
        return static_file(real_dirfile, mime='application/x-javascript')

    else:
        return static_file(real_dirfile)

    head = None
    body = None
    html_attr = None
    body_attr = None

    head = head_matcher.search(html)
    if head:
        head = head.group(1)
        body = body_matcher.search(html)
        if body:
            body_attr, body = body.groups()
        else:
            body = head_rest_matcher.search(html)
            if body:
                body = body.group(1)
            else:
                pass
    else:
        body = html_matcher.search(html)
        if body:
            body = body.group(1)
        else:
            body = html

    html_attr = html_attr_matcher.search(html)
    if html_attr:
        html_attr = html_attr.group(1)
    html_attr = html_attr or ''
    if lang_matcher.search(html_attr) is None:
        html_attr += ' lang="en"'

    layer_path = os.path.relpath(
        d.real_layer_dir,
        # real_dirfile will definitely be a file and not a directory,
        # so .parent is the directory it is in.
        real_dirfile.parent
    ) 
    mtime = formatdate(real_dirfile.stat().st_mtime, localtime=True)

    final_html = _template(
        'c/doc/retro-raw.jinja',
        layer_path=layer_path,
        head=head or '',
        body=body or '',
        body_attr=body_attr or '',
        html_attr=html_attr or '',
        mtime=mtime
    )

    return static_data(
        bytes(final_html, 'latin-1'),
        exact_mime='text/html' # Mozilla 3 doesn't accept a charset
    )
