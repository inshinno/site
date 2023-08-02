import re
import urllib.parse
from copy import copy

from bs4 import BeautifulSoup
from slugify import slugify

from .article import ArticleCache


def toc(html: str):
    soup = BeautifulSoup(html, 'html.parser')

    headers = soup.find_all(['h1', 'h2', 'h3', 'h4'])

    if not headers:
        return html, []

    ans = []

    id_orders = {}

    min_level = [int(header.name[1]) for header in headers]
    if len(min_level) == 1:
        [min_level] = min_level
    else:
        min_level = min(*min_level)

    for original_header in headers:
        spaces = '&_resp;' * (int(original_header.name[1]) - min_level) * 2

        header = copy(original_header)
        for a in header.find_all('a'):
            span = soup.new_tag('span')
            span.string = a.string
            a.replace_with(span)

        text = spaces + header.decode_contents()

        id_attr = original_header.get('id')

        if not id_attr:
            id_attr = slugify(header.get_text(), allow_unicode=True)

            if len(id_attr) > 50:
                id_attr = id_attr[:50].rsplit('-', 1)[0] + '...'

            id_attr = urllib.parse.quote(id_attr, safe='')

            if id_attr in id_orders:
                id_orders[id_attr] += 1 
                id_attr = id_attr + '-' + str(id_orders[id_attr]) 
            else:
                id_orders[id_attr] = 1

        original_header['id'] = id_attr

        ans.append((id_attr, text))

    return str(soup), ans


class TocArticleCache(ArticleCache):
    def check_time(self, key):
        return super().check_time(key)
    
    def update(self, key):
        article = super().update(key)
        if not article:
            return None
        
        return toc(article)
