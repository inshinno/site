from fastapi import FastAPI, Form
from fastapi.requests import Request
from fastapi.responses import HTMLResponse
from cc_render import cc_render
import json
import os
import time


def route_msgboard(app: FastAPI):
    @app.get('/m')
    @app.get('/m/', include_in_schema=False)
    async def proc_msgboard():
        return HTMLResponse(cc_render(
            template_path='m',
            template_name='msgboard-t.html'
        ))

    datapath = 'database/m/msgboard/'

    def initData():
        indexFilepath = datapath + 'index.json'
        indexTimestamp = os.stat(indexFilepath).st_mtime

        with open(indexFilepath) as indexFile:
            indexDict = json.load(indexFile)

        sectionIndexes = [int(n) for n in indexDict.keys()]
        data = list(indexDict.values())
        totalNum = sectionIndexes[len(data) - 1]

        return indexDict, indexTimestamp, sectionIndexes, data, totalNum

    global indexDict, indexTimestamp, sectionIndexes, data, totalNum
    indexDict, indexTimestamp, sectionIndexes, data, totalNum = initData()

    def syncData():
        global indexDict, indexTimestamp, sectionIndexes, data, totalNum
        indexFilepath = datapath + 'index.json'

        if os.stat(indexFilepath).st_mtime > indexTimestamp:
            indexDict, indexTimestamp, sectionIndexes, data, totalNum = initData()

    def seekSectionIndex(n, i=None):
        if i == None:
            i = len(sectionIndexes) - 2

        if sectionIndexes[i] <= n and sectionIndexes[i + 1] >= n:
            return i
        elif sectionIndexes[i] > n:
            return seekSectionIndex(n, int(i / 2))
        else:
            return seekSectionIndex(n, i + int((len(data) - 1 - i) / 2))

    def loadData(seci):
        if isinstance(data[seci], str):
            with open(datapath + data[seci]) as contentFile:
                data[seci] = json.load(contentFile)

    @app.get('/m/q')
    async def proc_querymessages(index: int = 0):
        global indexDict, indexTimestamp, sectionIndexes, data, totalNum
        syncData()

        if len(data) <= 1:
            return {'totalNum': 0, 'length': 0, 'ended': True, 'messages': []}

        ended = False
        begini = max(0, totalNum - 1 - max(index, 0))
        endi = min(totalNum - index - 11, totalNum - 1)

        if endi < 0:
            endi = -1
            ended = True

        messages = []

        seci = seekSectionIndex(begini)
        loadData(seci)

        for i in range(begini, endi, -1):
            if i < sectionIndexes[seci]:
                seci -= 1
                loadData(seci)

            datai = data[seci][i - sectionIndexes[seci]].copy()
            del(datai['ua'])
            messages.append(datai)

        return {'totalNum': totalNum, 'length': begini - endi, 'ended': ended,
                'messages': messages}

    @app.post('/m/submit')
    async def proc_submitmessage(request: Request, name: str = Form(...),
                                 id: str = Form(...), idType: int = Form(...),
                                 content: str = Form(...)):
        message = {
            'timestamp': time.ctime(),
            'ua': request.headers.get('user-agent'),
            'name': name,
            'id': id,
            'idType': idType,
            'content': content
        }

        global indexDict, indexTimestamp, sectionIndexes, data, totalNum
        syncData()

        lastSectionLength = (
            sectionIndexes[len(data) - 1] - sectionIndexes[len(data) - 2])

        if len(data) <= 1 or lastSectionLength >= 9:
            newFilename = int(indexDict[str(totalNum)])

            seci = len(data) - 1
            data[seci] = [message]
            data.append(newFilename)

            sectionIndexes.append(totalNum + 1)
            indexDict[str(totalNum + 1)] = newFilename + 1

            newFilename = '%d.json' % newFilename
            indexDict[str(totalNum)] = newFilename

            with open(datapath + newFilename, 'w') as contentFile:
                json.dump(data[seci], contentFile)

        else:
            seci = len(data) - 2
            loadData(seci)
            data[seci].append(message)

            contentFilename = indexDict[str(sectionIndexes[seci])]
            with open(datapath + contentFilename, 'w') as contentFile:
                json.dump(data[seci], contentFile)

            sectionIndexes[seci + 1] += 1
            indexDict[str(totalNum + 1)] = indexDict.pop(str(totalNum))

        totalNum += 1

        with open(datapath + 'index.json', 'w') as indexFile:
            json.dump(indexDict, indexFile)
