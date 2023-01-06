from jinja2 import Environment, FileSystemLoader
import minify_html
import re

# won't update once loaded until restart
loader_cache = {}
template_cache = {}


script_pattern = re.compile('<script([^>]*?)>(?!</)(.+?)</script>', flags=re.S)

def add_scripts_legal_info(html: str) -> str:
    return script_pattern.sub(
        '<script\\1>// @license magnet:?xt=urn:btih:1f739d935676111cfff4b4693e3816e664797050&dn=gpl-3.0.txt GPL-v3-or-Later\n\\2// @license-end</script>',
        html
    )


def cc_render(template_path: str, template_name: str, template_minify = True, **kwargs) -> str:
    if template_path not in loader_cache:
        loader_cache[template_path] = Environment(
            loader=FileSystemLoader(['template', 'template/' + template_path])
        )

    if template_path not in template_cache:
        template_cache[template_path] = {}

    if template_name not in template_cache[template_path]:
        template_cache[template_path][template_name] = (
            loader_cache[template_path].get_template(template_name)
        )

    rendered_page = template_cache[template_path][template_name].render(**kwargs)

    if template_minify:
        rendered_page = add_scripts_legal_info(minify_html.minify(
            rendered_page,
            minify_js=True, minify_css=True, keep_comments=True
        ))

    return rendered_page
