from fastapi import FastAPI

from srv import err, storage, content, msgboard, botboard

app = FastAPI(docs_url=None, redoc_url=None)

app.include_router(err.app)
app.include_router(storage.app)
app.include_router(content.app)
app.include_router(msgboard.app)
app.include_router(botboard.app)

# @app.get('/s/article')
# async def proc_test():
#     return 'It works!'