from fastapi import FastAPI
from fastapi.requests import Request
from fastapi.responses import HTMLResponse, RedirectResponse
from urllib.parse import unquote
from cc_render import cc_render
import os


def route_botboard(app: FastAPI):

    @app.get('/m/234')
    @app.get('/m/234/', include_in_schema=False)
    async def proc_bot(request: Request):

        boardpath = 'database/m/234bot/%s-%s.out'
        c = request.cookies

        id = unquote(str(c.get('id')))
        id_type = unquote(str(c.get('idType')))
        name = unquote(c['name']) if 'name' in c else c.get('id')

        boardpath = boardpath % (id_type, id)

        output = []

        if not os.access(boardpath, os.R_OK):
            return RedirectResponse(request.url_for('proc_msgboard'))

        try:
            with open(boardpath) as boardfile:
                output = boardfile.read().split('\n\n')
                output = [p for p in output if p]

                if output[0].startswith('# '):
                    title = output[0].split('\n', 2)
                    greeting = title[1]
                    title = title[0][2:]
                    del(output[0])

                else:
                    raise IndexError

        except (IOError, IndexError):
            title = None
            greeting = name

        return HTMLResponse(cc_render(
            template_path='m',
            template_name='botboard-t.html',
            id=id,
            title=title,
            greeting=greeting,
            time=int(os.stat(boardpath).st_mtime * 1000),
            output=output
        ))
