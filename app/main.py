from fastapi import FastAPI

import sys
sys.path.append('./srv')

from a.saam import route_saam
from err import route_err
from storage import route_storage
from content import route_content
from msgboard import route_msgboard
from botboard import route_botboard

app = FastAPI(docs_url=None, redoc_url=None)

route_saam(app)
route_err(app)
route_storage(app)
route_content(app)
route_msgboard(app)
route_botboard(app)

# @app.get('/s/article')
# async def proc_test():
#     return 'It works!'