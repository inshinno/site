from fastapi import APIRouter, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from .cc_render import cc_render
import magic
import os

app = APIRouter()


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
