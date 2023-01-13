from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, FileResponse, RedirectResponse
from pathlib import PurePath, Path
from cc_render import cc_render
from email.utils import formatdate
from io import StringIO
import magic
import os
import re


def route_storage(app: FastAPI):
    @app.get('/c/pub')
    @app.get('/c/pub/{urlpath:path}')
    async def proc_pub(urlpath: str = ''):

        path = 'database/c/pub/' + urlpath

        if not os.access(path, os.R_OK):
            raise HTTPException(404)

        if not Path(path).is_dir():
            return FileResponse(path)

        list = os.listdir(path)
        items = []

        for filename in list:
            itempath = path + '/' + filename
            stat = os.stat(itempath)
            isdir = Path(itempath).is_dir()

            items.append({
                'isdir': isdir,
                'name': filename,
                'size': '' if isdir else stat.st_size,
                'type': 'directory' if isdir else magic.from_file(itempath),
                'cdate': stat.st_mtime * 1000
            })

        return HTMLResponse(cc_render(
            template_path='c',
            template_name='fileview-t.html',
            path=PurePath('/c/pub/' + urlpath).as_posix(),
            items=items
        ))

    html_matcher = re.compile(
        r"(?:<[Hh][Tt][Mm][Ll].*?>)(.*?)(?:</[Hh][Tt][Mm][Ll]>|$)", re.DOTALL)
    html_attr_matcher = re.compile(
        r"(?:<[Hh][Tt][Mm][Ll])(.*?)(?:>)", re.DOTALL)
    head_matcher = re.compile(
        r"(?:<[Hh][Ee][Aa][Dd].*?>)(.*?)(?:</[Hh][Ee][Aa][Dd]>|<[Bb][Oo][Dd][Yy].*?>|$)", re.DOTALL)
    head_rest_matcher = re.compile(
        r"(?:</[Hh][Ee][Aa][Dd]>)(.*?)(?:</[Bb][Oo][Dd][Yy]>|</[Hh][Tt][Mm][Ll]>|$)", re.DOTALL)
    body_matcher = re.compile(
        r"(?:<[Bb][Oo][Dd][Yy])(.*?)(?:>)(.*?)(?:</[Bb][Oo][Dd][Yy]>|</[Hh][Tt][Mm][Ll]>|$)", re.DOTALL)

    @app.get('/c/retro/{urlpath:path}')
    async def proc_retro(urlpath: str = ''):

        path = 'database/c/retro/' + urlpath

        if Path(path).is_dir():
            if urlpath == '' or urlpath.endswith('/'):
                path += 'index.htm'
            else:
                return RedirectResponse('/c/retro/' + path + '/')

        if not os.access(path, os.R_OK):
            path = 'static/c/retro/' + urlpath
            if not os.access(path, os.R_OK):
                raise HTTPException(404)

        head = ''
        body = ''
        html_attr = ''
        body_attr = ''

        if (path.lower().endswith('.htm') or path.lower().endswith('.html')):
            with open(path, 'r', encoding='latin-1') as htmlfile:
                html = htmlfile.read()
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

        elif (path.lower().endswith('.js')):
            # Mozilla 3 compatible
            return FileResponse(path, media_type='application/x-javascript')

        else:
            return FileResponse(path)

        dirname = os.path.dirname(path)
        relpath = os.path.relpath('database/c/retro', dirname)
        mtime = formatdate(os.path.getmtime(path), localtime=True)

        return HTMLResponse(
            bytes(cc_render(
                template_path='c/retro',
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
