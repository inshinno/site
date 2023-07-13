import os
from datetime import datetime, timezone
from pathlib import PurePath
from urllib.parse import quote

import babel.dates
import magic
from catalog.dispatch import DispatchRecord
from catalog.getnav import (branch_or_title, canonical_directory,
                            is_hidden_layer)
from handler.helper import lang_nodash
from handler.response import error, redirect, static_file
from handler.template import dgettext, format_decimal, template

from .articles import article_all

file_host = 'https://srv.strear.cc'


def layer_nav_files(
    layer_path: PurePath, rest_dirfile: PurePath,
    parent_layer: dict | None, lang: str | None
):
    def trim_name(name: str):
        return name[:16] + '…' if len(name) > 16 else name

    nav = []

    layer_path_display = (
        '…/%s' % layer_path.name if len(layer_path.parts) > 2
        else layer_path.as_posix()
    )

    for i, p in enumerate(rest_dirfile.parents):
        link_label = None

        if len(p.parts) == 0:
            link_label = dgettext(lang, 'c', 'first-level folder')
        elif i == 0:
            link_label = dgettext(lang, 'c', 'upper folder')
        elif i == 1:
            link_label = '../..'
        
        link_name = (
            layer_path_display if len(p.parts) == 0
            else trim_name(p.name)
        )

        nav.append((
            canonical_directory(layer_path / p),
            link_name,
            link_label
        ))

    # as general_layer_nav() in layernav.py

    if parent_layer:
        nav.append((
            canonical_directory(layer_path.parent),
            branch_or_title(parent_layer, layer_path.parts[-2]),
            '%s/..' % layer_path_display
        ))

    if len(layer_path.parts) > 2:
        nav.append((
            '/',
            dgettext(lang, 'a', 'homepage'),
            '_'
        ))

    return nav


def ignore_dir(dirname: str, sublayers: dict[str, dict]):
    if dirname == 'assets':
        return True # as in dispatch.py

    try_sublayer = sublayers.get(dirname)

    if try_sublayer:
        if is_hidden_layer(try_sublayer):
            return True

    return False


def reduce_type_details(type_str: str):
    comma_index = type_str.find(',')
    if comma_index != -1:
        type_str = type_str[:comma_index]

    if len(type_str) > 30:
        space_index = type_str.find(' ', 30)

        if space_index == -1:
            space_index = type_str.rfind(' ', 0, 30)

        if space_index != -1:
            type_str = type_str[:space_index] + '…'
        else:
            type_str = type_str[:30] + '…'

    return type_str


def human_file_size(lang: str | None, bytes: float):
    if bytes == '':
        return ''

    thresh = 1024

    if abs(bytes) < thresh:
        return str(bytes) + ' B'

    units = ['KiB', 'MiB', 'GiB', 'TiB', 'PiB', 'EiB', 'ZiB', 'YiB']
    u = -1

    while abs(bytes) >= thresh and u < len(units) - 1:
        bytes /= thresh
        u += 1

    return dgettext(lang, 'c', '{n} {bytes}').format(
        n=format_decimal(lang, round(bytes, 1)),
        bytes=units[u]
    )


def handle_files(d: DispatchRecord):
    real_dirfile = d.real_layer_dir / d.rest_dirfile
    full_path = d.layer_path / d.rest_dirfile

    if not real_dirfile.exists():
        return error(404)

    is_dir = real_dirfile.is_dir()

    if is_dir != d.is_dir_request:
        return redirect(full_path, is_dir, d.request)

    if not is_dir:
        return static_file(real_dirfile, d.query)

    items = []
    file_num, dir_num = 0, 0

    is_first_level = d.rest_dirfile.as_posix() == '.'

    for file in real_dirfile.iterdir():
        stat = None
        is_dir = None

        try:
            is_dir = os.path.isdir(file)
            stat = os.stat(file)
        except:
            continue # permission denied

        if not stat:
            continue # got something void from filesystem

        if is_first_level:
            if is_dir and ignore_dir(file.name, d.sublayers):
                continue
            if file.name == 'index.md':
                continue

        if is_dir:
            dir_num += 1
        else:
            file_num += 1

        layer_rest_file = file.relative_to(d.real_layer_dir)

        path = (d.layer_path / layer_rest_file).as_posix()
        if is_dir:
            path = quote(path + '/')
        else:
            path = file_host + path

        mtime = stat.st_mtime

        item = {
            'is_dir': is_dir,
            'data_path': path,
            'data_size': stat.st_size,
            'display_name': file.name,
            'data_mtime': mtime,
            'display_mtime': (
                babel.dates.format_datetime(
                    datetime.fromtimestamp(mtime, tz=timezone.utc),
                    format='short', locale=lang_nodash(d.lang)
                )
            ),
            'data_type': (
                '' if is_dir
                else magic.from_buffer(file.open('rb').read(2048))
            )
        }

        items.append(item)

    # as in files.ts
    items.sort(key=lambda n: n['data_type'].lower())

    marginal = article_all.get((d.real_layer_dir, d.layer_path, 'index.md'))

    return template(
        'c/fileview.jinja',

        items=items,
        file_num=file_num,
        dir_num=dir_num,
        marginal=marginal,

        reduce_type_details=reduce_type_details,
        human_file_size=lambda n: human_file_size(d.lang, n),

        title=dgettext(d.lang, 'c', 'Index of {path}').format(path=full_path),
        branch=d.branch,
        branch_path=d.branch_path,
        lang=d.lang,
        navigators=d.navigators,
        layer_nav=layer_nav_files(d.layer_path, d.rest_dirfile, d.parent_layer, d.lang)
    )
