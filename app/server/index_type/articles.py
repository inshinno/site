from datetime import datetime, timezone
from pathlib import Path, PurePath

import babel.dates
from catalog.cache import Cache
from catalog.dispatch import DispatchRecord
from catalog.getindex import get_front_matter
from handler.helper import image_with_meta, lang_nodash
from handler.response import error, redirect
from handler.template import dgettext, template

from .article_lib.article import ArticleCache
from .article_lib.layernav import general_layer_nav
from .article_lib.pagination import select_page
from .article_lib.search import _filter_search
from .article_lib.toc import TocArticleCache


class MetadataCache(Cache[Path, dict]):
    def check_time(self, dirfile: Path):
        return dirfile.stat().st_mtime if dirfile.exists() else None
    
    def update(self, dirfile: Path):
        return get_front_matter(dirfile)


metadata_all = MetadataCache()
article_all = ArticleCache()
article_all_with_toc = TocArticleCache()


def _metadata(real_layer_dir: Path, article_file: str | None = None):
    if article_file:
        m = metadata_all.get(real_layer_dir / article_file)
        if m is None: # m == {} is ok
            raise LookupError('invalid entry in articles list')
        return m
    else:
        m = metadata_all.get(real_layer_dir / 'index.md')
        if m is None: # m == {} is ok
            raise LookupError('lost article list metadata')
        return m
    

def _find_in_layer(real_layer_dir: Path, article_name: str) -> (
    tuple[str | None, str | None] | None
):
    layer_metadata = _metadata(real_layer_dir)

    if 'articles' not in layer_metadata:
        return None
    
    articles = layer_metadata.get('articles') or []
    
    if article_name not in articles:
        return None
    
    index = articles.index(article_name)
    prev_name = articles[index - 1] if index > 0 else None
    next_name = articles[index + 1] if index < len(articles) - 1 else None

    return prev_name, next_name


def layer_nav_article(
    real_layer_dir: Path, layer_path: PurePath,
    prev_name: str | None, next_name: str | None, lang: str | None
):
    nav = []
    
    nav.append((
        './',
        dgettext(lang, 'a', 'list pages'),
        '_'
    ))

    if prev_name:
        nav.append((
            './%s' % prev_name,
            _metadata(real_layer_dir, '%s.md' % prev_name).get('title'),
            dgettext(lang, 'a', 'previous page')
        ))

    if next_name:
        nav.append((
            './%s' % next_name,
            _metadata(real_layer_dir, '%s.md' % next_name).get('title'),
            dgettext(lang, 'a', 'next page')
        ))

    # if this layer is not the root layer
    if len(layer_path.parts) > 1:
        nav.append((
            '/',
            dgettext(lang, 'a', 'homepage'),
            '_'
        ))

    return nav


def _collect_tags(real_layer_dir: Path):
    layer_metadata = _metadata(real_layer_dir)

    if 'tags' not in layer_metadata:
        tags = set()

        for a in layer_metadata.get('articles') or []:
            m = _metadata(real_layer_dir, '%s.md' % a)
            tags.update(m.get('tags') or [])

        layer_metadata['tags'] = tags

    return layer_metadata['tags']


def _filter_tag(real_layer_dir: Path, articles: list[str], tag: str):
    filtered_articles = []

    for a in articles:
        m = _metadata(real_layer_dir, '%s.md' % a)
        if tag in (m.get('tags') or []):
            filtered_articles.append(a)
    
    return filtered_articles


def _select_articles(
    real_layer_dir: Path, layer_path: PurePath, query: dict[str, str]
):
    metadata = _metadata(real_layer_dir)

    articles = metadata.get('articles')
    if not articles:
        return [], 1, 0, 1
    
    alter_descriptions = {}

    if query.get('qort'):
        tag_collection = _collect_tags(real_layer_dir)
        if query['qort'] in tag_collection:
            query['tag'] = query['qort']
        else:
            query['q'] = query['qort']
        
    if query.get('tag'):
        articles = _filter_tag(real_layer_dir, articles, query['tag'])
        
    if query.get('q'):
        articles, alter_descriptions = _filter_search(
            real_layer_dir, articles, query['q']
        )

    per_page = 10
    current_page = int(query['p']) if 'p' in query else 1

    articles_num = len(articles)
    articles, pages_num = select_page(articles, per_page, current_page)

    article_entries = []

    for a in articles:
        e = _metadata(real_layer_dir, '%s.md' % a)

        article_entries.append({
            'titleimage': (
                image_with_meta(
                    real_layer_dir / 'assets' / a / e['titleimage'],
                    layer_path / 'assets' / a / e['titleimage'],
                    256
                ) if 'titleimage' in e
                else None
            ),
            'path': layer_path / a,
            'title': e.get('title') or a,
            'date': e.get('date'),
            'description': (
                alter_descriptions[a] if a in alter_descriptions
                else e.get('description')
            )
        })

    return article_entries, pages_num, articles_num, current_page


def _handle_listview(d: DispatchRecord):
    if not d.is_dir_request:
        return redirect(d.layer_path, True, d.request)
    
    if not d.real_layer_dir.is_dir():
        return error(404)
    
    tag_collection = _collect_tags(d.real_layer_dir)

    selection = _select_articles(
        d.real_layer_dir, d.layer_path, d.query
    )
    article_entries, pages_num, articles_num, current_page = selection

    marginal = article_all.get((d.real_layer_dir, d.layer_path, 'index.md'))

    return template(
        's/listview.jinja',

        query=d.query,
        article_entries=article_entries,
        pages_num=pages_num,
        current_page=current_page,
        marginal=marginal,
        tag_collection=tag_collection,
        articles_num=articles_num,

        title=d.title,
        branch=d.branch,
        branch_path=d.branch_path,
        lang=d.lang,
        navigators=d.navigators,
        layer_nav=general_layer_nav(d.layer_path, d.parent_layer, d.sublayers, d.lang)
    )


def _handle_article(d: DispatchRecord):
    if d.is_dir_request:
        return redirect(d.layer_path, False, d.request)
    
    article_name = d.rest_dirfile.as_posix()
    article_file = '%s.md' % article_name
    within_parent = _find_in_layer(d.real_layer_dir, article_name)

    if not within_parent:
        return error(403)
    
    prev_name, next_name = within_parent

    metadata = _metadata(d.real_layer_dir, article_file)
    articles_num = len(_metadata(d.real_layer_dir).get('articles') or [])

    article_and_toc = article_all_with_toc.get((
        d.real_layer_dir, d.layer_path, article_file
    ))

    if not article_and_toc:
        return error(404)
    
    article, toc = article_and_toc
    
    tag_collection = _collect_tags(d.real_layer_dir)

    return template(
        's/article.jinja',

        article=article,
        metadata=metadata,
        date=(
            metadata.get('date') or
            babel.dates.format_date(datetime.fromtimestamp(
                (d.real_layer_dir / d.layer_path / article_file).stat().st_mtime,
                tz=timezone.utc
            ), format='short', locale=lang_nodash(d.lang))
        ),
        toc=toc,
        titleimage=(
            image_with_meta(
                d.real_layer_dir / 'assets' / article_name / metadata['titleimage'],
                d.layer_path / 'assets' / article_name / metadata['titleimage']
            ) if 'titleimage' in metadata
            else None
        ),
        tag_collection=tag_collection,
        articles_num=articles_num,

        title=metadata.get('title') or article_name,
        branch=d.branch,
        branch_path=d.branch_path,
        lang=d.lang,
        navigators=d.navigators,
        layer_nav=layer_nav_article(
            d.real_layer_dir, d.layer_path, prev_name, next_name, d.lang
        )
    )


def handle_articles(d: DispatchRecord):
    if d.rest_dirfile.as_posix() == '.':
        return _handle_listview(d)
    else:
        return _handle_article(d)
