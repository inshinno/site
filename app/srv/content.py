from fastapi import FastAPI, HTTPException
from fastapi.requests import Request
from fastapi.responses import HTMLResponse
from pathlib import PurePath, Path
from PIL import Image, ExifTags
from cc_render import cc_render
import os
import json
import md4c
import re
import subprocess
import time


def route_content(app: FastAPI):
    parser_flags = 0
    for flag in [md4c.MD_FLAG_LATEXMATHSPANS,
                 md4c.MD_FLAG_PERMISSIVEURLAUTOLINKS,
                 md4c.MD_FLAG_TABLES]:
        parser_flags |= flag

    parser = md4c.HTMLRenderer(parser_flags)

    relpath_pattern = re.compile(
        '((?:src|href)[\\s]*?)(?:\\=[\\s]*?[\\\"\\\'])(?!/)'
        + '(?!.[^\\\"\\\']+\\:[\\/]*)(.*?)(?:[\\s\\\"\\\'])'
    )

    def parse_article(mdtext, basepath: PurePath = None):
        content = parser.parse(mdtext)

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
            titleimage=basepath.joinpath(meta.get('titleimage')),
            tags=meta.get('tags'),
            date=meta.get('date'),
            article=article,
            tag_collection=catalog['tags'],
            layerpath=layerpath.as_posix(),
            prev=prev_article,
            next=next_article
        ))

    def patch_albumpage(catalog, basepath, datapath, layerpath, query):

        images = catalog['list']
        page_count = int(len(images) / 10) + 1
        page = int(query['p']) if 'p' in query else 1

        index = (page - 1) * 10
        images = dict(list(images.items())[index: index + 10])

        exif_tags = ExifTags.TAGS
        exif_tag_keys = list(exif_tags.keys())
        exif_tag_values = list(exif_tags.values())

        def get_exif_index(tag):
            return exif_tag_keys[exif_tag_values.index(tag)]

        exif_datekey = get_exif_index('DateTimeOriginal')
        exif_lockey = get_exif_index('GPSInfo')
        internalpath = PurePath('database', './' + basepath.as_posix())

        for imgname, datadict in images.items():
            imgpath = Path(internalpath, imgname)
            exif = Image.open(imgpath)._getexif()

            date = exif.get(exif_datekey)
            if not date:
                date = time.gmtime(imgpath.stat().st_ctime)
                date = time.strftime('%Y-%m-%d %H:%M:%S', date)

            datadict.update({
                'date': date,
                'location': exif.get(exif_lockey),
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
        anspath = datapath.with_suffix('.png')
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
        page_count = int(len(article_dict) / 10) + 1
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
