from fastapi import APIRouter, HTTPException
from fastapi.requests import Request
from fastapi.responses import HTMLResponse, FileResponse, RedirectResponse
from email.utils import formatdate
from hashlib import md5
from markdown_it import MarkdownIt
from markdown_it.common.utils import escapeHtml
from mdit_py_plugins.footnote import footnote_plugin
from mdit_py_plugins.deflist import deflist_plugin
from mdit_py_plugins.tasklists import tasklists_plugin
from mdit_py_plugins.anchors import anchors_plugin
from mdit_py_plugins.container import container_plugin
from mdit_py_plugins.dollarmath import dollarmath_plugin
from pathlib import PurePath, Path
from PIL import Image, ExifTags
from urllib.parse import unquote
from .cc_render import cc_render
import os
import json
import re
import requests
import subprocess
import time

app = APIRouter()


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
parser.use(footnote_plugin)
parser.use(deflist_plugin)
parser.use(tasklists_plugin)
parser.use(anchors_plugin, min_level=1, max_level=4,
           permalink=True, permalinkSymbol='# ', permalinkBefore=True,
           permalinkSpace=False)
parser.use(container_plugin, name='callout', render=render_callout)
parser.use(dollarmath_plugin)

whatever_parser = MarkdownIt('commonmark')

relpath_pattern = re.compile(
    '((?:src|href)[\\s]*?)(?:\\=[\\s]*?[\\\"\\\'])(?![/#])'
    + '(?!.[^\\\"\\\']+\\:[\\/]*)(.*?)(?:[\\s\\\"\\\'])'
)


def parse_article(mdtext, basepath: PurePath = None, parser = parser):
    content = parser.render(mdtext)

    if basepath:
        content = relpath_pattern.sub(
            '\\1=\"' + basepath.as_posix() + '/\\2\"', content)

    return content


catalogs = {}


def get_catalog(folder: Path):
    catalogpath = folder.joinpath('catalog.json')

    if not os.access(catalogpath, os.R_OK):
        raise HTTPException(404)

    mtime = catalogpath.stat().st_mtime

    if folder not in catalogs or mtime > catalogs[folder]['time']:
        with catalogpath.open() as catalog_file:
            catalogs[folder] = json.load(catalog_file)
            catalogs[folder]['time'] = mtime

        if catalogs[folder].get('type') == 'article-set':
            tag_collection = {}

            for article in catalogs[folder]['list'].values():
                for tag in article['tags']:
                    if tag in tag_collection:
                        tag_collection[tag] += 1
                    else:
                        tag_collection[tag] = 1

            catalogs[folder]['tags'] = tag_collection

    return catalogs[folder]


def patch_article(catalog, basepath, layerpath, articlepath):
    if not (os.access(articlepath, os.R_OK)
            and articlepath.stem in catalog['list']):
        raise HTTPException(404)

    meta = catalog['list'][articlepath.stem]

    with articlepath.open() as mdfile:
        article = parse_article(mdfile.read(), basepath)

    prev_article = None
    next_article = None

    all_articles = list(catalog['list'].keys())
    index = all_articles.index(articlepath.stem)

    if index >= 1:
        prev_article = all_articles[index - 1]
        prev_article = {
            'path': layerpath.joinpath(prev_article).as_posix(),
            'title': catalog['list'][prev_article]['title']
        }

    if index < len(all_articles) - 1:
        next_article = all_articles[index + 1]
        next_article = {
            'path': layerpath.joinpath(next_article).as_posix(),
            'title': catalog['list'][next_article]['title']
        }

    return HTMLResponse(cc_render(
        template_path='s',
        template_name='article-t.html',
        basepath=basepath.as_posix(),
        title=meta.get('title'),
        subtitle=meta.get('subtitle'),
        titleimage=basepath.joinpath(
            meta.get('titleimage')) if meta.get('titleimage') else None,
        tags=meta.get('tags'),
        date=meta.get('date'),
        article=article,
        tag_collection=catalog['tags'],
        layerpath=layerpath.as_posix(),
        prev=prev_article,
        next=next_article
    ))


coord_desc = {}


def get_coord_desc(record):

    def get_gps_exif_index(name):
        for tag, tagName in ExifTags.GPSTAGS.items():
            if tagName == name:
                return tag
        return None

    EXIF_LATITUDE_REF = get_gps_exif_index('GPSLatitudeRef')
    EXIF_LATITUDE = get_gps_exif_index('GPSLatitude')
    EXIF_LONGITUDE_REF = get_gps_exif_index('GPSLongitudeRef')
    EXIF_LONGITUDE = get_gps_exif_index('GPSLongitude')

    lat = record.get(EXIF_LATITUDE)
    lng = record.get(EXIF_LONGITUDE)
    north = record.get(EXIF_LATITUDE_REF) != 'S'
    east = record.get(EXIF_LONGITUDE_REF) != 'W'

    lat = (1 if north else -1) * float(lat[0] + lat[1] / 60 + lat[2] / 3600)
    lng = (1 if east else -1) * float(lng[0] + lng[1] / 60 + lng[2] / 3600)
    coord = (round(lat, 6), round(lng, 6))

    if coord not in coord_desc:
        try:
            api_path = '/ws/geocoder/v1/?key=6KNBZ-UM6KW-NHSRB-OO5AW-S3YCS-VPB2Z&location=%f,%f' % coord
            api_sk = 'o6mbi2QTlnL0A7hjBLRQodSloyawjM7'

            api_url = api_url = 'https://apis.map.qq.com%s&sig=%s' % (
                api_path, md5((api_path + api_sk).encode()).hexdigest())
            map_data = requests.get(api_url, timeout=0.2).json()['result']

            if 'formatted_addresses' in map_data and 'recommend' in map_data['formatted_addresses']:
                coord_desc[coord] = map_data['formatted_addresses']['recommend']
            else:
                coord_desc[coord] = ','.join(
                    filter(None, map_data['address_component'].values()))

        except:
            pass

    return coord_desc.get(coord) or coord


def patch_albumpage(catalog, basepath, datapath, layerpath, query):

    images = catalog['list']
    page_count = int((len(images) - 1) / 10) + 1
    page = int(query['p']) if 'p' in query else 1

    index = (page - 1) * 10
    images = dict(list(images.items())[index: index + 10])

    def get_exif_index(name):
        for tag, tagName in ExifTags.TAGS.items():
            if tagName == name:
                return tag
        return None

    EXIF_DATEKEY = get_exif_index('DateTimeOriginal')
    EXIF_GPSKEY = get_exif_index('GPSInfo')

    internalpath = PurePath('database', './' + basepath.as_posix())

    for imgname, datadict in images.items():
        imgpath = Path(internalpath, imgname)
        exif = Image.open(imgpath)._getexif()

        date = exif.get(EXIF_DATEKEY)
        if not date:
            date = time.gmtime(imgpath.stat().st_ctime)
            date = time.strftime('%Y-%m-%d %H:%M:%S', date)

        coord = exif.get(EXIF_GPSKEY)
        if coord:
            coord = get_coord_desc(coord)

        datadict.update({
            'date': date,
            'location': coord,
        })

    return HTMLResponse(cc_render(
        template_path='s',
        template_name='album-t.html',
        basepath=basepath.as_posix(),
        images=images,
        page_count=page_count,
        layerpath=layerpath,
        current_page=page
    ))


def patch_layerindex(parent_catalog, catalog,
                     basepath, articlepath, layerpath):

    if not (os.access(articlepath, os.R_OK)
            and articlepath.stem in catalog['list']):
        raise HTTPException(400)

    layerlinks = []

    if 'list' in parent_catalog and 'index' in parent_catalog['list']:
        layerlinks.append({
            'name': '..',
            'title': parent_catalog['list']['index']['title']
        })

    meta = catalog['list'][articlepath.stem]

    with articlepath.open() as mdfile:
        article = parse_article(mdfile.read(), basepath)

    for entry in catalog['list']:
        if entry != 'index':
            layerlinks.append({
                'name': entry,
                'title': catalog['list'][entry]['title']
            })

    return HTMLResponse(cc_render(
        template_path='s',
        template_name='layerindex-t.html',
        basepath=basepath.as_posix(),
        title=meta.get('title'),
        date=meta.get('date'),
        article=article,
        layerpath=layerpath.as_posix(),
        layerlinks=layerlinks
    ))


def thumbnail_path(datapath):
    datapath = PurePath('database', './' + datapath.as_posix())
    anspath = datapath.with_suffix('.webp')
    anspath = anspath.with_name('thumbnail-' + anspath.name)

    if not os.access(anspath, os.R_OK):
        os.system('convert %s[0] -thumbnail 256x256 %s' % (
            datapath, anspath
        ))

    return PurePath('/', anspath.relative_to('database')).as_posix()


def select_article(article_dict, query, datapath):
    if query.get('tag'):
        ans = {}

        for name, meta in article_dict.items():
            if query['tag'] in meta['tags']:
                ans[name] = meta

        article_dict = ans

    if query.get('q'):
        search_command = ['ag', '--heading', '-m', '1',
                          '-C', '0', '-W', '120', '-Q', query['q']]
        search_command.extend(
            ['%s.md' % n for n in article_dict.keys()]
        )

        search_result = subprocess.run(search_command, cwd=datapath,
                                       capture_output=True, text=True,
                                       errors='ignore').stdout
        search_result = search_result.strip().split('\n')

        ans = {}
        name = None

        for s in search_result:
            if not name:
                name = s[:-3]
            else:
                new_entry = article_dict[name].copy()
                new_entry['subtitle'] = s
                ans[name] = new_entry
                name = None

        article_dict = ans

    return article_dict


def patch_listview(catalog, basepath, datapath,
                   articlepath, layerpath, query):
    articles = []

    article_dict = select_article(catalog['list'], query, datapath)
    page_count = int((len(article_dict) - 1) / 10) + 1
    page = query['p'] if 'p' in query else 1

    index = (page - 1) * 10
    article_dict = list(article_dict.items())[index: index + 10]

    for a, e in article_dict:
        articles.append({
            'titleimage': (
                thumbnail_path(
                    basepath.with_name(a).joinpath(e['titleimage'])
                ) if 'titleimage' in e else None
            ),
            'location': layerpath.joinpath(a).as_posix(),
            'tags': ', '.join(e['tags']),
            'title': e['title'],
            'date': e['date'],
            'description': e.get('subtitle')
        })

    marginal = ''
    if os.access(articlepath, os.R_OK):
        with articlepath.open() as mdfile:
            marginal = parse_article(mdfile.read(), basepath)

    return HTMLResponse(cc_render(
        template_path='s',
        template_name='listview-t.html',
        basepath=basepath.as_posix(),
        query=query,
        articles=articles,
        page_count=page_count,
        article_count=len(article_dict),
        current_page=page,
        marginal=marginal,
        tag_collection=catalog['tags'],
        layerpath=layerpath.as_posix()
    ))


@app.get('/s/{urlpath:path}')
async def proc_content(request: Request, urlpath: str = ''):

    urlpath = './' + urlpath

    datapath = Path('database/s', urlpath)
    parent_catalog = get_catalog(Path('database/s',
                                      PurePath(urlpath).parent))

    if parent_catalog.get('type') == 'article-set':
        return patch_article(
            catalog=parent_catalog,
            basepath=PurePath('/s/res', urlpath),
            articlepath=datapath.with_suffix('.md'),
            layerpath=PurePath('/s', PurePath(urlpath).parent)
        )

    else:
        catalog = get_catalog(datapath)
        articlepath = datapath.joinpath('index.md')

        if catalog.get('type') == 'article-set':
            return patch_listview(
                catalog=catalog,
                basepath=PurePath('/s/res', urlpath, 'index'),
                datapath=datapath,
                articlepath=articlepath,
                layerpath=PurePath('/s', urlpath),
                query=request.query_params
            )

        elif catalog.get('type') == 'album':
            return patch_albumpage(
                catalog=catalog,
                basepath=PurePath('/s/res', urlpath),
                datapath=datapath,
                layerpath=PurePath('/s', urlpath),
                query=request.query_params
            )

        else:
            return patch_layerindex(
                parent_catalog=parent_catalog,
                catalog=catalog,
                basepath=PurePath('/s/res', urlpath, 'index'),
                articlepath=articlepath,
                layerpath=PurePath('/s', urlpath)
            )


# --------------- Whatever mode


html_matcher = re.compile(
    r"(?:<[Hh][Tt][Mm][Ll](?:\s.*?)?>)(.*?)(?:</[Hh][Tt][Mm][Ll]>|$)", re.DOTALL)
html_attr_matcher = re.compile(
    r"(?:<[Hh][Tt][Mm][Ll])(\s.*?)(?:>)", re.DOTALL)
lang_matcher = re.compile(
    r"\s+[Ll][Aa][Nn][Gg]=", re.DOTALL)
head_matcher = re.compile(
    r"(?:<[Hh][Ee][Aa][Dd](?:\s.*?)?>)(.*?)(?:</[Hh][Ee][Aa][Dd]>|<[Bb][Oo][Dd][Yy].*?>|$)", re.DOTALL)
head_rest_matcher = re.compile(
    r"(?:</[Hh][Ee][Aa][Dd]>)(.*?)(?:</[Bb][Oo][Dd][Yy]>|</[Hh][Tt][Mm][Ll]>|$)", re.DOTALL)
body_matcher = re.compile(
    r"(?:<[Bb][Oo][Dd][Yy])((?:\s.*?)?)(?:>)(.*?)(?:</[Bb][Oo][Dd][Yy]>|</[Hh][Tt][Mm][Ll]>|$)", re.DOTALL)


@app.get('/c/we')
async def proc_retro(request: Request):

    realurlpath = request.url.query
    urlpath = os.path.abspath(unquote(realurlpath))

    if not urlpath.startswith('/c/page'):
        # Back then browsers only correctly supported redirecting to absolute URLs
        return RedirectResponse(request.base_url.replace(path='/c/page/'))

    filepath = 'database/c/we' + urlpath.removeprefix('/c/page')

    testpath = os.path.abspath(unquote(os.path.dirname(realurlpath)))
    if os.path.isdir(filepath):
        if not testpath == urlpath:
            return RedirectResponse(request.base_url.replace(path=urlpath + '/'))
        else:
            filepath = os.path.join(filepath, 'index.htm')
    else:
        if not testpath == os.path.dirname(urlpath):
            return RedirectResponse(request.base_url.replace(path=urlpath))

    fileext = os.path.splitext(filepath)[1]

    if fileext in ['.htm', '.html']:
        if not os.access(filepath, os.R_OK):
            filepath = os.path.splitext(filepath)[0] + '.md'
            fileext = '.md'

    if not os.access(filepath, os.R_OK):
        filepath = 'static/c/we' + urlpath.removeprefix('/c/page')
        if not os.access(filepath, os.R_OK):
            raise HTTPException(404)

    html = ''

    if fileext in ['.md']:
        with open(filepath, 'r', encoding='latin-1') as mdfile:
            article = parse_article(mdfile.read(), parser=whatever_parser)
            html = cc_render(
                template_path='c/we',
                template_name='mdretro-t.html',
                template_minify=False,
                filename=PurePath(filepath).stem,
                article=article
            )

    elif fileext in ['.htm', '.html']:
        with open(filepath, 'r', encoding='latin-1') as htmlfile:
            html = htmlfile.read()

    elif fileext in ['.js']:
        # Mozilla 3 compatible
        return FileResponse(filepath, media_type='application/x-javascript')

    else:
        return FileResponse(filepath)

    head = ''
    body = ''
    html_attr = ''
    body_attr = ''

    try:
        head = head_matcher.search(html).group(1)
        (body_attr, body) = body_matcher.search(html).groups()
    except:
        if head == '':
            try:
                body = html_matcher.search(html).group(1)
            except:
                body = html
        else:
            try:
                body = head_rest_matcher.search(html).group(1)
            except:
                pass
    try:
        html_attr = html_attr_matcher.search(html).group(1)
    except:
        pass
    if lang_matcher.search(html_attr) is None:
        html_attr += ' lang="en"'

    # treat '...//...' as a two-level directory '.../_/...'
    # instead of omitting it
    dirname = os.path.dirname(realurlpath.replace(
        '//', '/_/').replace('//', '/_/'))
    relpath = os.path.relpath('/c/page', dirname)
    mtime = formatdate(os.path.getmtime(filepath), localtime=True)

    return HTMLResponse(
        bytes(cc_render(
            template_path='c/we',
            template_name='retro-t.html',
            template_minify=False,
            head=head,
            body=body,
            body_attr=body_attr,
            html_attr=html_attr,
            relpath=relpath,
            mtime=mtime
        ), 'latin-1'),
        media_type=None,  # don't return charset
        headers={
            'Content-Type': 'text/html'
        }
    )
