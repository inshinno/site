from starlette.applications import Starlette
from starlette.requests import Request
from starlette.routing import Route

from . import entry


async def handle(request: Request):
    ans = await entry.resolve(
        str(request.scope['raw_path'], 'utf-8'),
        dict(request.query_params),
        request
    )

    return ans


app = Starlette(routes=[
    Route('/{full_path:path}', endpoint=handle, methods=['GET', 'POST'])
])
