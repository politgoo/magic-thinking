# -*- coding: utf-8 -*-
"""Сборка онлайн-версии из файла эксперимента без Builder (нужен PsychoPy 2025.1.1).
Запуск: python compile_js.py magic_vkr.psyexp <папка>
Пишет magic_vkr.js, magic_vkr-legacy-browsers.js и index.html, затем проверяет, что локальный скрипт PsychoPy
собирается без синтаксических ошибок."""
import sys, os, io
from psychopy.experiment import Experiment
src, outdir = sys.argv[1], sys.argv[2]
exp = Experiment(); exp.loadFromXML(src)
exp.saveToXML(src)  # пересохранение в формате установленной версии
os.makedirs(outdir, exist_ok=True)
for modular, name in ((True, 'magic_vkr.js'), (False, 'magic_vkr-legacy-browsers.js')):
    script = exp.writeScript(expPath=os.path.join(outdir, 'magic_vkr.psyexp'), target='PsychoJS', modular=modular)
    if not isinstance(script, str): script = script.getvalue()
    with io.open(os.path.join(outdir, name), 'w', encoding='utf-8-sig') as f: f.write(script)
    print(name, len(script))

# index.html: заголовок страницы виден на вкладке и в предпросмотре ссылки (например, в Telegram),
# поэтому имя файла эксперимента в нём заменено нейтральным названием. Экспорт из Builder вернёт прежний заголовок.
html_path = os.path.join(outdir, 'index.html')
if os.path.exists(html_path):
    h = io.open(html_path, encoding='utf-8').read()
    old_title = '<title>magic_vkr [PsychoPy]</title>'
    if old_title in h:
        h = h.replace(old_title, '<title>Исследование принятия решений</title>\n'
            '    <meta property="og:title" content="Исследование принятия решений">\n'
            '    <meta property="og:description" content="Исследование для выпускной работы на факультете психологии РАНХиГС. Проходится на компьютере, занимает 15–20 минут.">')
        io.open(html_path, 'w', encoding='utf-8').write(h); print('index.html: заголовок заменён')
    # jQuery, jQuery UI и PreloadJS: PsychoPy подключает их с cdn.jsdelivr.net. Если копии лежат в lib/vendor,
    # страница берёт их оттуда и не зависит от доступности стороннего сервера у участника.
    vendor = {'https://cdn.jsdelivr.net/npm/jquery-ui-dist@1.12.1/jquery-ui.min.css': './lib/vendor/jquery-ui.min.css',
              'https://cdn.jsdelivr.net/npm/jquery@3.6.0/dist/jquery.min.js': './lib/vendor/jquery.min.js',
              'https://cdn.jsdelivr.net/npm/jquery-ui-dist@1.12.1/jquery-ui.min.js': './lib/vendor/jquery-ui.min.js',
              'https://cdn.jsdelivr.net/npm/preloadjs@1.0.1/lib/preloadjs.min.js': './lib/vendor/preloadjs.min.js'}
    h = io.open(html_path, encoding='utf-8').read()
    if all(os.path.exists(os.path.join(outdir, v[2:])) for v in vendor.values()):
        for k, v in vendor.items(): h = h.replace(k, v)
        io.open(html_path, 'w', encoding='utf-8').write(h); print('index.html: библиотеки подключены из lib/vendor')
    else:
        print('index.html: в lib/vendor нет копий библиотек, оставлены ссылки на cdn.jsdelivr.net')

# локальный скрипт PsychoPy: проверка, что код Python в компонентах синтаксически верен
import py_compile, tempfile
script = exp.writeScript(expPath=os.path.join(outdir, 'magic_vkr.psyexp'), target='PsychoPy')
if not isinstance(script, str): script = script.getvalue()
tmp = os.path.join(tempfile.mkdtemp(), 'magic_vkr_local.py')
io.open(tmp, 'w', encoding='utf-8').write(script)
py_compile.compile(tmp, doraise=True); print('local python script compiles,', len(script), 'chars')
