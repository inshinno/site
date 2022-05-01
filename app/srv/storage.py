from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from pathlib import PurePath, Path
from cc_render import cc_render
import magic
import os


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
                'class': 'folder-item' if isdir else 'file-item',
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
