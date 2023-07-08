from pathlib import Path
import subprocess


def _filter_search(real_layer_dir: Path, articles: list[str], query: str):
    search_command = ['ag', '--heading', '-m', '1',
                      '-C', '0', '-W', '120', '-Q', query]
    search_command.extend(
        ['%s.md' % n for n in articles]
    )

    search_result = subprocess.run(search_command, cwd=real_layer_dir,
                                   capture_output=True, text=True,
                                   errors='ignore').stdout
    search_result = search_result.strip().split('\n')

    filtered_articles = []
    alter_descriptions = {}

    name = None
    for s in search_result:
        if not name:
            name = s[:-3]
        else:
            alter_descriptions[name] = s
            filtered_articles.append(name)
            name = None

    return filtered_articles, alter_descriptions
