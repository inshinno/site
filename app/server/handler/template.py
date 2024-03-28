from pathlib import Path
import re

import minify_html
import babel.numbers
from babel.support import Translations
from catalog.cache import Cache
from handler.helper import lang_nodash
from jinja2 import Environment, FileSystemLoader, Template
from starlette.responses import HTMLResponse, JSONResponse

web_templates = Path('../frontend/serve/html')
web_translations = Path('../frontend/serve/i18n')


class TemplateCache(Cache[str, Template]):
    def __init__(self, in_dir: Path):
        super().__init__()
        self.template_env = Environment(
            loader=FileSystemLoader(in_dir), autoescape=True
        )

    def check_time(self, name: str):
        template = web_templates / name
        return template.stat().st_mtime if template.exists() else None
    
    def update(self, name: str):
        return self.template_env.get_template(name)


class TranslationCache(Cache[tuple[str, str], Translations]):
    def update(self, key):
        lang, domain = key
        return Translations.load(web_translations, lang_nodash(lang), domain)
    

templates = TemplateCache(web_templates)
translations = TranslationCache()


def dgettext(lang: str | None, domain: str, message: str):
    if not lang:
        return message

    translate = translations.get((lang, domain))
    if not translate:
        return message

    return translate.gettext(message)


def dngettext(lang: str | None, domain: str, message: str, message2: str, n: int):
    if not lang:
        return message

    translate = translations.get((lang, domain))
    if not translate:
        return message

    return translate.ngettext(message, message2, n)


def format_decimal(lang: str | None, n: float):
    return babel.numbers.format_decimal(n, locale=lang_nodash(lang))


def _template(name: str, **params):
    def here_t(domain, message):
        return dgettext(params.get('lang'), domain, message)

    def here_t_plural(domain, message, message2, n):
        return dngettext(params.get('lang'), domain, message, message2, n)

    params['dgettext'] = here_t
    params['dngettext'] = here_t_plural

    template = templates.get(name)
    if not template:
        raise FileNotFoundError('missing template')

    return template.render(params)


def template_not_minified(name: str, **params):
    output = _template(name, **params)

    return HTMLResponse(output)


_inline_librejs_begin = re.compile(r'^\s*\/\/\s*@license\s+(\S+)\s+(\S+).*?\n', re.S)
_inline_librejs_end = re.compile(r'^\s*\/\/\s*@license-end\s*$', re.S)

def keep_inline_librejs(html: str, minified: str):
    if not '@license' in html:
        return minified

    html_seg = re.split(r'(<script.*?>|</script>)', html)
    minhtml_seg = re.split(r'(<script.*?>|</script>)', minified)

    for i in range(1, len(minhtml_seg) - 1):
        if (
            minhtml_seg[i - 1].startswith('<script') and
            minhtml_seg[i + 1].startswith('</script')
        ):
            match_begin = _inline_librejs_begin.match(html_seg[i])
            match_end = _inline_librejs_end.match(
                html_seg[i][html_seg[i].rstrip().rfind('\n'):]
            )

            if match_begin and match_end:
                minhtml_seg[i] = (
                    '//@license %s %s\n' % (match_begin.group(1), match_begin.group(2)) +
                    minhtml_seg[i] + '/*@license-end*/'
                )

    return ''.join(minhtml_seg)


def restore_spaces(html: str):
    return html.replace('&_resp;', ' ')


def template(name: str, **params):
    output = _template(name, **params)

    minified_output = minify_html.minify(
        output,
        minify_js=True, minify_css=True, keep_comments=True
    )
    minified_output = restore_spaces(minified_output)
    minified_output = keep_inline_librejs(output, minified_output)

    return HTMLResponse(minified_output)


_translated_languages = [
    d.name for d in web_translations.iterdir() if (d / 'LC_MESSAGES').is_dir()
]


def choose_web_language(accept_lang: str | None):
    if not accept_lang:
        return None

    for l in accept_lang.split(','):
        required_lang = l.split(';')[0]

        for l in [required_lang, required_lang.split('-')[0]]:
            result = next((s for s in _translated_languages if s.startswith(l)), None)
            if result:
                return result.replace('_', '-')

    return None


def json(data):
    return JSONResponse(data)