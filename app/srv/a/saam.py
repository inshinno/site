from babel.support import Translations, Locale
from babel.dates import format_date
from datetime import date, datetime
from fastapi import FastAPI, Form, HTTPException, File
from fastapi import UploadFile, WebSocket
from fastapi.requests import Request
from fastapi.responses import HTMLResponse, RedirectResponse
from jinja2 import Environment, FileSystemLoader
from multiprocessing import Process
from pydantic import BaseModel
from subprocess import Popen
from threading import Thread
from websockets.exceptions import ConnectionClosed
import asyncio
import fcntl
import ffmpeg
import json
import os
import pty
import redis
import shutil
import struct
import termios
import time
import urllib
import uuid


def route_saam(app: FastAPI):

    env_extensions = ['jinja2.ext.i18n']
    loader = FileSystemLoader(['template', 'template/a/saam'])
    env = Environment(extensions=env_extensions, loader=loader)

    available_locales = []
    for i in os.scandir('template/a/saam/lang'):
        if i.is_dir():
            available_locales.append(
                {'code': i.name,
                 'name': Locale.parse(i.name, sep='-').get_display_name(i.name)})

    def init_translations(request: Request, env: Environment):

        request_locales = []

        if 'lang' in request.query_params:
            request_locales.append(Locale.parse(
                request.query_params['lang'], sep='-'))
        else:
            for il in request.headers['accept-language'].split(','):
                split_pos = il.find(';')
                il = il[:split_pos] if split_pos != -1 else il
                request_locales.append(Locale.parse(il, sep='-'))

        translations = Translations.load(
            'template/a/saam/lang', request_locales)
        env.install_gettext_translations(translations)

        return request_locales

    @app.get('/a/saam')
    @app.get('/a/saam/')
    async def proc_root(request: Request):

        url = '/a/saam/intro'
        if request.url.query != '':
            url += '?' + request.url.query
        return RedirectResponse(url)

    @app.get('/a/saam/intro/')
    @app.get('/a/saam/base/')
    @app.get('/a/saam/display/')
    def normalize_redirect(request: Request):

        p = request.url.path.split('/')
        target = '/' + '/'.join([var for var in p if var])
        if request.url.query != '':
            target += '?' + request.url.query
        return RedirectResponse(target)

    @app.get('/a/saam/intro')
    async def proc_intro(request: Request):

        init_translations(request, env)
        return HTMLResponse(env.get_template('intro-t.html').render(
            lang_list=available_locales
        ))

    @app.get('/a/saam/base')
    async def proc_base(request: Request):

        init_translations(request, env)
        return HTMLResponse(env.get_template('base-t.html').render(
            lang_list=available_locales
        ))

    @app.get('/a/saam/base/q')
    async def proc_base_query(request: Request):

        query = urllib.parse.unquote(request.url.query).lower()
        demos = []

        for i in os.scandir('database/a/saam/demos'):
            f = open(i.path + '/id.json', 'r')
            id = json.loads(f.read())

            if query == '' or id['name'].lower().find(query) != -1:
                demos.append({'name': id['name'],
                              'storage': i.name,
                              'rating': id['rating']})

            f.close()

        return demos

    @app.get('/a/saam/base/detail/{query}')
    async def proc_base_detail(request: Request, query):

        path = 'database/a/saam/demos/' + query + '/id.json'

        if not os.access(path, os.R_OK):
            raise HTTPException(status_code=404)

        f = open(path, 'r')
        data = json.loads(f.read())
        f.close()

        return data

    @app.post('/a/saam/base/rate')
    async def proc_base_rate(dr: int = Form(...), id: str = Form(...)):
        if dr > 2 or dr < -2:
            raise HTTPException(status_code=400)

        path = 'database/a/saam/demos/' + id + '/id.json'

        if not os.access(path, os.R_OK | os.W_OK):
            raise HTTPException(status_code=404)

        f = open(path, 'r+')
        data = json.loads(f.read())

        data['rating'] += dr

        f.seek(0)
        f.truncate()
        f.write(json.dumps(data))
        f.close()

        return data['rating']

    @app.post('/a/saam/base/del')
    async def proc_base_delete(id: str = Form(...)):
        path = 'database/a/saam/demos/' + id + '/.db-lock'

        if not os.access(path, os.R_OK):
            open(path, 'x').close()
            time.sleep(1)
            os.remove(path)
            return

        else:
            os.remove(path)
            shutil.move('database/a/saam/demos/' + id,
                        'database/a/saam/recycle/' + id)
            return

    def prepareDatabase(file: File, type: str, name: str, uploader: str):

        id = uuid.uuid1().hex
        path = 'database/a/saam/pending/' + id

        os.mkdir(path)

        clip = open(path + '/clip', 'wb')
        file.seek(0)
        clip.write(file.read())
        file.close()
        clip.close()

        stream = ffmpeg.input(path + '/clip')

        if type.startswith('image'):
            stream.output(path + '/1.png', vframes=1).run()
            stream.output(path + '/cover.jpg',
                          vf='scale=320:-1', vframes=1).run()

            id_json = open(path + '/id.json', 'w')
            id_json.write(json.dumps({
                'name': name,
                'rating': 0,
                'static': True,
                'uploader': uploader,
                'date': time.strftime('%Y-%m-%d', time.localtime())
            }))
            id_json.close()

        else:
            duration = float(ffmpeg.probe(path + '/clip')
                             ['format']['duration'])

            stream.output(path + '/%d.jpg', r=16).run()
            stream.output(path + '/wave.mp3').run()
            stream.output(path + '/cover.jpg', vf='scale=320:-1',
                          ss=int(duration/3), vframes=1).run()

            imglist = open(path + '/imglist.txt', 'w')
            imglist_skip = open(path + '/imglist-skip.txt', 'w')

            frame_count = 1
            while os.access(path + '/' + str(frame_count) + '.jpg', os.R_OK):
                imglist.write(str(frame_count) + '.jpg' + '\n')

                if frame_count % 4 == 0:
                    imglist_skip.write(str(frame_count) + '.jpg' + '\n')

                frame_count += 1

            imglist.close()
            imglist_skip.close()

            id_json = open(path + '/id.json', 'w')
            id_json.write(json.dumps({
                'name': name,
                'rating': 0,
                'uploader': uploader,
                'date': time.strftime('%Y-%m-%d', time.localtime())
            }))
            id_json.close()

        shutil.move(path, 'database/a/saam/demos/' + id)
        return

    @app.post('/a/saam/base/add')
    async def proc_base_upload(file: UploadFile = File(...),
                               name: str = Form(...),
                               uploader: str = Form(...)):

        Process(target=prepareDatabase, args=(
            file.file, file.content_type, name, uploader)).start()
        return

    @app.get('/a/saam/display')
    async def proc_display(request: Request, id: str):

        init_translations(request, env)
        return HTMLResponse(env.get_template('display-t.html').render(
            lang_list=available_locales
        ))

    pend_channel_msg = redis.Redis(
        host='localhost', port=1502, decode_responses=True)

    @app.post('/a/saam/display/channeld')
    async def proc_display_daemon(fileno: int = Form(...),
                                  w: int = Form(...),
                                  h: int = Form(...)):

        pend_channel_msg.set('a/saam/ch/%d' %
                             fileno, json.dumps({'w': w, 'h': h}))
        return

    @app.websocket('/a/saam/display/channel-s')
    async def proc_display_channel(websocket: WebSocket):

        await websocket.accept()
        options = await websocket.receive_json()

        path = 'database/a/saam/demos/' + options['id']

        if not os.access(path + '/id.json', os.R_OK):
            raise HTTPException(status_code=404)

        f = open(path + '/id.json', 'r')
        data = json.loads(f.read())
        f.close()

        args = ['../../make/posix/saam',
                '--autoscale',
                '--density=32']

        if 'static' in data and data['static']:
            args.append('--interval=1000')
            args.append('--loop')
            args.append('1.png')

            if options['mono']:
                args.append('--monochrome')
        else:
            if options['mono']:
                args.append('--interval=125/2')
                args.append('--monochrome')
                args.append(':imglist.txt')
            else:
                args.append('--interval=250')
                args.append(':imglist-skip.txt')

        pop, pottom = pty.openpty()
        winsize = struct.pack('HHHH', options['h'], options['w'], 0, 0)
        fcntl.ioctl(pop, termios.TIOCSWINSZ, winsize)

        def update_size():
            pend_msg = pend_channel_msg.get('a/saam/ch/%d' % pop)
            if pend_msg is None:
                return

            pend_pack = json.loads(pend_msg)
            pend_struct = struct.pack(
                'HHHH', pend_pack['h'], pend_pack['w'], 0, 0)
            fcntl.ioctl(pop, termios.TIOCSWINSZ, pend_struct)
            pend_channel_msg.delete('a/saam/ch/%d' % pop)

        await websocket.send_json({'fileno': pop})
        proc = Popen(args=args, stdout=pottom, cwd=path)

        begin_time = time.perf_counter()

        try:
            os.close(pottom)
            while True:
                if pend_channel_msg.exists('a/saam/ch/%d' % pop):
                    Thread(target=update_size).start()

                timestamp = int((time.perf_counter() - begin_time) * 1000)

                await websocket.send_bytes(struct.pack(
                    'L1016s', timestamp, os.read(pop, 1016)))

        except OSError:
            return
        except ConnectionClosed:
            return

        finally:
            os.close(pop)
            await websocket.close()
