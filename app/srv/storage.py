from fastapi import FastAPI, HTTPException
from fastapi.requests import Request
from fastapi.responses import HTMLResponse, FileResponse, RedirectResponse
from cc_render import cc_render
from email.utils import formatdate
from urllib.parse import unquote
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

        if not os.path.isdir(path):
            return FileResponse(path)

        list = os.listdir(path)
        items = []

        for filename in list:
            itempath = path + '/' + filename
            stat = os.stat(itempath)
            isdir = os.path.isdir(itempath)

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
            path=os.path.normpath('/c/pub/' + urlpath),
            items=items
        ))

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

        if not urlpath.startswith('/~'):
            return RedirectResponse(request.base_url.replace(path='/~/'))

        filepath = 'database/c/we' + urlpath.removeprefix('/~')

        testpath = os.path.abspath(unquote(os.path.dirname(realurlpath)))
        if os.path.isdir(filepath):
            if not testpath == urlpath:
                return RedirectResponse(request.base_url.replace(path=urlpath + '/'))
            else:
                filepath = os.path.join(filepath, 'index.htm')
        else:
            if not testpath == os.path.dirname(urlpath):
                return RedirectResponse(request.base_url.replace(path=urlpath))

        if not os.access(filepath, os.R_OK):
            filepath = 'static/c/we' + urlpath.removeprefix('/~')
            if not os.access(filepath, os.R_OK):
                raise HTTPException(404)

        head = ''
        body = ''
        html_attr = ''
        body_attr = ''

        if (filepath.lower().endswith('.htm') or filepath.lower().endswith('.html')):
            with open(filepath, 'r', encoding='latin-1') as htmlfile:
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
                if lang_matcher.search(html_attr) is None:
                    html_attr += ' lang="en"'

        elif (filepath.lower().endswith('.js')):
            # Mozilla 3 compatible
            return FileResponse(filepath, media_type='application/x-javascript')

        else:
            return FileResponse(filepath)

        # treat '...//...' as a two-level directory '.../_/...'
        # instead of omitting it
        dirname = os.path.dirname(realurlpath.replace('//', '/_/').replace('//', '/_/'))
        relpath = os.path.relpath('/~', dirname)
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
