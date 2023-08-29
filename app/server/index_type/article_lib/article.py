import re
from pathlib import Path, PurePath
from bs4 import BeautifulSoup

from markdown_it import MarkdownIt
from markdown_it.common.utils import escapeHtml
from mdit_py_plugins.container.index import container_plugin
from mdit_py_plugins.deflist.index import deflist_plugin
from mdit_py_plugins.dollarmath.index import dollarmath_plugin
from mdit_py_plugins.footnote.index import footnote_plugin
from mdit_py_plugins.front_matter.index import front_matter_plugin
from mdit_py_plugins.tasklists import tasklists_plugin

from catalog.cache import Cache


def render_callout(self, tokens, idx, _options, env):
    title_tag = ''

    if tokens[idx].nesting == 1:
        tokens[idx].attrJoin("class", "callout")
        title = re.match('^callout\\s+(.+)$', tokens[idx].info.strip())
        if title:
            title_tag = '<h5>' + escapeHtml(title[1]) + '</h5>\n'

    return self.renderToken(tokens, idx, _options, env) + title_tag


parser = MarkdownIt('commonmark')
parser.enable('table')
parser.enable('strikethrough')
parser.use(front_matter_plugin)
parser.use(footnote_plugin)
parser.use(deflist_plugin)
parser.use(tasklists_plugin)
parser.use(container_plugin, name='callout', render=render_callout)
parser.use(dollarmath_plugin)


# relpath_pattern = re.compile(
#     r'((?:src|href)[\s]*\=(?:[\s]*\"(?!\")|[\s]*\'(?!\')|(?!\s|\"|\')))(?![/#\.])(?![^\"\']+\:)'
# )


def process_links(html: str, prefix: str):
    soup = BeautifulSoup(html, 'html.parser')

    for link in soup.find_all('a', href=True):
        if link['href'].startswith('http') and not link.get('target') and not link.get('rel'):
            link['target'] = '_blank'
            link['rel'] = 'noopener'

    for attr in ['src', 'href']:
        resources = soup.select('[%s]' % attr)

        for element in resources:
            value = element[attr]
            if isinstance(value, list):
                value = value[0]

            is_absolute = bool(re.match(r'^[a-z]+:|^[/#\.]', value))
            if not is_absolute:
                element[attr] = prefix + '/' + value

    return str(soup)


class ArticleCache(Cache[tuple[Path, PurePath, str], str]):
    @staticmethod
    def check_time(key):
        real_layer_dir, _, rest_dirfile = key
        dirfile = real_layer_dir / rest_dirfile

        return dirfile.stat().st_mtime if dirfile.exists() else None
    
    @staticmethod
    def update(key):
        real_layer_dir, layer_path, rest_dirfile = key
        dirfile = real_layer_dir / rest_dirfile

        article = dirfile.read_text()
        article = parser.render(article).strip()

        assets_base = layer_path / 'assets' / rest_dirfile
        assets_base = assets_base.with_suffix('').as_posix()

        article = process_links(article, assets_base)

        return article
