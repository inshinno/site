import re
import urllib.parse
from pathlib import Path, PurePath

from bs4 import BeautifulSoup

from catalog.cache import Cache
from .article import ArticleCache


def toc(html: str):
    soup = BeautifulSoup(html, 'html.parser')

    headers = soup.find_all(['h1', 'h2', 'h3', 'h4'])

    if not headers:
        return html, []

    ans = []

    id_dict = {}

    min_level = min(*[int(header.name[1]) for header in headers])

    for header in headers:
        spaces = '&ensp;' * (int(header.name[1]) - min_level) * 2
        text = spaces + header.get_text()
        
        id_attr = re.sub('\\s+', '-', text)
        if len(id_attr) > 50:
            id_attr = id_attr[:50].rsplit('-', 1)[0] + '...'
            
        if id_attr in id_dict:
            id_dict[id_attr] += 1 
            id_attr = id_attr + '-' + str(id_dict[id_attr]) 
        else:
            id_dict[id_attr] = 1
        
        header['id'] = id_attr
        id_attr = urllib.parse.quote(id_attr)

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
