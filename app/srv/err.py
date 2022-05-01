from fastapi import FastAPI
from fastapi.requests import Request
from fastapi.responses import HTMLResponse
from urllib.parse import quote
from cc_render import cc_render
import redis


def route_err(app: FastAPI):
    database = redis.Redis(
        host='localhost', port=1502, decode_responses=True)

    @app.get('/err/p/{errcode}')
    @app.get('/err/p/{errcode}/{urlpath:path}')
    async def proc_err(errcode: int, urlpath: str = '/'):

        query = 'err/c/%d' % errcode

        occurcount = int(database.get(
            query) if database.exists(query) else 0) + 1
        database.set(query, occurcount)

        return HTMLResponse(cc_render(
            template_path='err',
            template_name='err-t.html',
            errcode=errcode,
            urlpath=quote(urlpath),
            occurcount=occurcount
        ), status_code=errcode)
