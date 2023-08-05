import re
from datetime import datetime, timezone
from itertools import islice
from pathlib import Path
from urllib.parse import unquote, quote

import babel.dates
import yaml
from catalog.cache import Cache, Spool
from catalog.dispatch import DispatchRecord
from handler.response import error, redirect, redirect_get
from handler.template import dngettext, json, template
from starlette.requests import Request

from .article_lib.layernav import general_layer_nav
from .articles import article_all

general_message_dir = 'messages'

yaml_spool: dict[Path, list[dict]] = {}
max_messages_per_yaml = 10


class MessageSpool(Spool[Path, list[dict]]):
    @staticmethod
    def check_time(dirfile):
        return dirfile.stat().st_mtime if dirfile.exists() else None

    @staticmethod
    def update(dirfile):
        docs = yaml.safe_load_all(dirfile.read_bytes())
        return list(islice(docs, max_messages_per_yaml))


yaml_all = MessageSpool()


class VolumeRecorder(Cache[Path, int]):
    def check_time(self, real_layer_dir: Path):
        return real_layer_dir.stat().st_mtime if real_layer_dir.is_dir() else None

    def update(self, real_layer_dir: Path):
        def filename_number(f: Path):
            s = re.findall(r'^(\d+)\.', f.name)
            return int(s[0]) if s else -1

        last_file = None
        try:
            files = real_layer_dir.glob('*.yml')
            last_file = max(files, key=filename_number)
        except ValueError:
            return 0
        if not last_file:
            return 0

        last_filename_num = filename_number(last_file)
        if not last_filename_num >= 0:
            return 0
        
        last_yaml = yaml_all.get(last_file) or []

        volume = (
            last_filename_num * max_messages_per_yaml + len(last_yaml)
        )
        return volume


volume_record = VolumeRecorder()


async def handle_put_message(d: DispatchRecord):
    real_message_dir = d.real_layer_dir / general_message_dir

    # total_num is the exact index for next message
    total_num = volume_record.get(real_message_dir) or 0

    target_file = '%d.yml' % (total_num // max_messages_per_yaml)
    target_file = real_message_dir / target_file

    prev_messages = yaml_all.get(target_file) or []

    request: Request = d.request
    form = await request.form()

    name = form.get('name').strip()
    id_val = form.get('id').strip()
    id_type = form.get('idType') or '0'
    content = form.get('content') # keep the content as is, don't strip (msgboard.ts)

    for n in [form, name, id_val, id_type, content]:
        if not n:
            return error(400)
    
    if content.strip() == '':
        return error(400)

    try:
        id_type = int(str(id_type))
    except ValueError:
        return error(400)

    prev_messages.append({
        'timestamp': datetime.now(tz=timezone.utc),
        'ua': request.headers.get('user-agent'),
        'name': name,
        'id': id_val,
        'id_type': id_type,
        'content': content
    })

    target_file.parent.mkdir(parents=True, exist_ok=True)

    if target_file.exists():
        target_file.unlink()

    with target_file.open('w') as f:
        yaml.safe_dump_all(prev_messages, f)

    return None


def handle_get_message(d: DispatchRecord, as_json: bool):
    p = 0
    try:
        p = int(d.query.get('p', 0))
    except ValueError:
        return error(400)

    real_message_dir = general_message_dir

    show_form = True

    if d.query.get('234bot') == 'yes':
        id_type = unquote(str(d.request.cookies.get('idType')))
        id_val = quote(unquote(str(d.request.cookies.get('id'))), safe='')
        real_message_dir = 'for-%s-%s' % (id_type, id_val)
        show_form = False
    
    real_message_dir = d.real_layer_dir / real_message_dir

    total_num = volume_record.get(real_message_dir) or 0

    messages = []

    if p * max_messages_per_yaml < total_num and p >= 0:
        reversed_p = (total_num - 1) // max_messages_per_yaml - p

        real_message_file = real_message_dir / ('%d.yml' % reversed_p)

        for m in reversed(yaml_all.get(real_message_file) or []):
            messages.append({
                'timestamp': m['timestamp'].isoformat(), # timestamp should be a datetime
                'name': m['name'],
                'id': m['id'],
                'id_type': m['id_type'],
                'content': m['content']
            })

    title = (
        dngettext(
            d.lang, 'm', 'One message in total', '{num} messages in total', total_num
        ).format(num=total_num)
    )
    end = (p + 1) * max_messages_per_yaml >= total_num
    
    if as_json:
        return json({
            'p': p,
            'messages': messages,
            'end': end,
            'title': title
        })

    marginal = article_all.get((d.real_layer_dir, d.layer_path, 'index.md'))

    return template(
        'm/msgboard.jinja',

        p=p,
        messages=messages,
        end=end,
        show_form=show_form,
        query=d.query,
        marginal=marginal,

        title=title,
        branch=d.branch,
        branch_path=d.branch_path,
        lang=d.lang,
        navigators=d.navigators,
        layer_nav=general_layer_nav(d.layer_path, d.parent_layer, d.sublayers, d.lang)
    )


async def handle_messages(d: DispatchRecord):
    if not d.is_dir_request:
        return redirect(d.layer_path, True, d.request)

    as_json = False

    if 'format' in d.query:
        if d.query['format'] == 'json':
            as_json = True
        else:
            return error(400) # not implemented

    if d.request.method.lower() == 'post':
        ans = await handle_put_message(d)
        if as_json and ans is None:
            ans = json({ 'msg': 'ok' })
        if ans is not None:
            return ans
        else:
            # turn post into get
            return redirect_get(d.layer_path, True, d.request)

    return handle_get_message(d, as_json)
