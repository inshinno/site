import typing

from handler.template import choose_web_language, template
from redis import Redis

database = Redis(host='localhost', port=1502, decode_responses=True)

def errpage(query: dict, headers: typing.Mapping[str, str]):
    path = query.get('path') or '/'

    code = 502
    if 'code' in query:
        try:
            code = int(query['code'])
        except ValueError:
            pass

    occur_count = -1
    try:
        counter_query = 'err/c/%d' % code
        if database.exists(counter_query):
            occur_count = int(database.get(counter_query) or 0) + 1
        else:
            occur_count = 1
        database.set(counter_query, occur_count)
    except:
        pass

    return template(
        'etc/noindex/err.jinja',
        
        lang=choose_web_language(headers.get('accept-language')) or 'en',
        code=code,
        path=path,
        occur_count=occur_count
    )
