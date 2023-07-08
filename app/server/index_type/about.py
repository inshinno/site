from datetime import datetime, timezone

import babel.dates
from catalog.dispatch import DispatchRecord
from handler.helper import lang_nodash
from handler.response import error, redirect
from handler.template import template

from .article_lib.layernav import general_layer_nav

from .articles import _metadata, article_all_with_toc


def handle_about(d: DispatchRecord):
    if not d.is_dir_request:
        return redirect(d.layer_path, True, d.request)

    metadata = _metadata(d.real_layer_dir, 'index.md')

    article_and_toc = article_all_with_toc.get((
        d.real_layer_dir, d.layer_path, 'index.md'
    ))

    if not article_and_toc:
        return error(404)
    
    article, toc = article_and_toc

    return template(
        's/layerindex.jinja',

        article=article,
        date=(
            metadata.get('date') or
            babel.dates.format_date(datetime.fromtimestamp(
                (d.real_layer_dir / d.layer_path / 'index.md').stat().st_mtime,
                tz=timezone.utc
            ), format='short', locale=lang_nodash(d.lang))
        ),
        toc=toc,

        title=d.title,
        branch=d.branch,
        branch_path=d.branch_path,
        lang=d.lang,
        navigators=d.navigators,
        layer_nav=general_layer_nav(d.layer_path, d.parent_layer, d.sublayers, d.lang)
    )

