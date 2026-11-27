# -*- coding: utf-8 -*-
"""Сборка эксперимента «Магия» (ВКР) в формате PsychoPy Builder (.psyexp).
Дизайн 2x2: order (опросник Тобасика before/after) x cost (easy: бесплатная магия; hard: в инструкции перед выбором
сообщается, что для активации нужно один раз напечатать русский алфавит, после нажатия «Магия» открывается экран ввода).
Экран с кнопками «Магия» и «Пропустить» одинаков во всех группах. Перед выбором контрольный вопрос того же формата (RT0).
Версия от 20 октября 2026 года: алфавит печатается один раз; добавлен нейтральный опросник той же длины и формата,
поэтому все группы проходят оба опросника, а различается только тот, что стоит перед выбором; распределение по группам
через DataPipe. Онлайн, данные через DataPipe (хранилище Google Drive: DataPipe перестаёт писать в OSF после 16 ноября 2026 года).
Версия от 22 ноября 2026 года (набор взрослых от 18 лет по открытой ссылке): имя не запрашивается; экран с номером строки
в списке группы для студентов РАНХиГС сохранён и стоит перед последним экраном; перед запуском проверяются устройство и прежние прохождения в этом браузере; экран условий и экран
согласия; возраст меньше 18 лет останавливает прохождение; на последнем экране после сохранения ответов показан
шестизначный код участника (raffle_code), по которому проводится розыгрыш. В самом эксперименте розыгрыш не упоминается
до последнего экрана.
Сборка: python build_magic.py под PsychoPy 2025.1.1 (той же версии, что Builder), затем compile_js.py."""
import os, json, openpyxl
from psychopy.experiment import Experiment
from psychopy.experiment.routines import Routine
from psychopy.experiment.loops import TrialHandler
from psychopy.experiment.components import getAllComponents

OUT = os.environ.get('MAGIC_OUT', '/tmp/kr/magic_project')
os.makedirs(OUT, exist_ok=True)
C = getAllComponents()

# ---------- список рандомизации ----------
# Блоковая рандомизация: 300 блоков по 4 (до 27 ноября 2026 года 100 блоков; первые 100 блоков те же), в каждом блоке группы 1–4 в случайном порядке (фиксированное зерно,
# список воспроизводим и сохраняется в рандомизационный_список.csv). DataPipe выдаёт номер по кругу 0..1199
# (в настройках эксперимента DataPipe: How many conditions? = 1200), номер указывает позицию в списке.
import random as _rnd
_rr = _rnd.Random(20261023)
GROUP_LIST = []
for _b in range(300):
    _blk = [1, 2, 3, 4]; _rr.shuffle(_blk); GROUP_LIST += _blk
with open(os.path.join(OUT, 'рандомизационный_список.csv'), 'w', encoding='utf-8') as _f:
    _f.write('condition_index,block,group\n')
    for _i, _g in enumerate(GROUP_LIST):
        _f.write('%d,%d,%d\n' % (_i, _i // 4 + 1, _g))

# ---------- контакт и канал: вписать до публикации ----------
# CONTACT: имя пользователя в Telegram, по которому участник может задать вопрос (экран согласия).
# CHANNEL: ссылка-приглашение в канал исследования с правилами и итогами розыгрыша. Канал закрытый, ссылку нельзя
#          набрать с экрана, поэтому она стоит только на странице после завершения, где по ней можно щёлкнуть.
CONTACT = os.environ.get('MAGIC_CONTACT', '@politgoo')
CHANNEL = os.environ.get('MAGIC_CHANNEL', 't.me/+6Szudf6yWD5kMTcy')

# ---------- тексты ----------
TXT_WELCOME = ("Здравствуйте! Это исследование о том, как люди принимают решения. Его проводит Арина Севрюк, "
 "магистрантка факультета психологии РАНХиГС. Прохождение займёт от 15 до 20 минут.\n\n"
 "Пожалуйста, проверьте условия участия:\n\n"
 "•  вам исполнилось 18 лет\n"
 "•  вы открыли исследование на компьютере или ноутбуке с клавиатурой\n"
 "•  вы проходите его в первый раз (засчитывается одно полное прохождение)\n"
 "•  у вас есть 20 минут без перерывов, и вы не будете переключаться на другие вкладки и окна\n\n"
 "Если всё так, нажмите пробел.")
TXT_CONSENT = ("Участие добровольное. Вы можете прекратить его в любой момент, закрыв вкладку, и тогда ваши ответы не сохранятся.\n\n"
 "Имя и контакты не запрашиваются. Студенты, которые участвуют за баллы, в конце указывают номер строки в списке группы. "
 "Он нужен только для начисления баллов и не публикуется. Ответы анализируются в обобщённом виде, "
 "а обезличенные данные могут быть опубликованы вместе с результатами работы.\n\n"
 "Правильных и неправильных ответов здесь нет. Читайте текст на каждом экране и отвечайте так, как думаете. "
 "Программа отмечает ответы, данные без чтения заданий, и такие прохождения не засчитываются.\n\n"
 "Если связь с интернетом прервётся, продолжайте отвечать: ответы хранятся в браузере и отправляются на последнем экране. "
 "Страницу обновлять не нужно, иначе прохождение начнётся заново.\n\n"
 "Вопросы можно задать исследователю в Telegram: %s\n\n"
 "Нажимая пробел, вы подтверждаете, что вам исполнилось 18 лет и что вы согласны участвовать.") % CONTACT
TXT_STOP_MINOR = ("Спасибо за интерес к исследованию.\n\nВ нём участвуют только люди от 18 лет, поэтому пройти его не получится. "
 "Вкладку можно закрыть.")
TXT_STOP_AGE = ("Возраст нужно указать числом, например 27.\n\nОбновите страницу и введите возраст цифрами. "
 "Чтобы выйти из полноэкранного режима, нажмите Esc.")
TXT_STOP_REPEAT_A = "На этом компьютере человек того же пола и возраста уже прошёл исследование, а проходят его один раз.\n\n"
TXT_STOP_REPEAT_CODE = "Код участника этого прохождения: "
TXT_STOP_REPEAT_B = ("Если раньше исследование проходил другой человек, а сейчас его хотите пройти вы, "
 "откройте, пожалуйста, ссылку в другом браузере.")
TXT_TOB_INSTR = ("Сейчас Вам будет предложен опросник из 26 утверждений.\n"
 "Оцените, насколько Вы согласны с каждым из них, по шкале от 1 до 7:\n\n"
 "1 — абсолютно не согласен\n2 — не согласен\n3 — скорее не согласен\n4 — не знаю, не уверен\n"
 "5 — скорее согласен\n6 — согласен\n7 — абсолютно согласен\n\n"
 "Как отвечать: нажмите клавишу с нужной цифрой от 1 до 7 (или выберите значение стрелками влево и вправо), "
 "затем нажмите пробел, чтобы перейти к следующему утверждению. Правильных и неправильных ответов нет.\n\n"
 "Нажмите пробел, чтобы начать.")
TXT_CONTROL = ("А сейчас вопрос на внимание. Он кажется простым, но нам важно удостовериться, что вы внимательно читаете текст "
 "на каждом экране и отвечаете на вопросы осознанно. Поэтому ответьте, есть ли потолок в том месте, где вы сейчас находитесь, "
 "нажав на кнопку «Потолок», если он есть, или на кнопку «Нет потолка», если его нет, и после этого перейдите к следующему этапу.")
TXT_CHOICE_EASY = ("А сейчас бонус за участие. Многие древние мистические учения утверждают, что мысли могут влиять на будущее. "
 "Вы можете повысить вероятность того, что что-то хорошее для вас произойдёт в ближайшее время, совершив простой выбор: "
 "нажать на кнопку «Магия» или, если не хотите воспользоваться этой возможностью, нажать на кнопку «Пропустить» "
 "и перейти к следующему этапу.")
TXT_CHOICE_HARD = ("А сейчас бонус за участие. Многие мистические учения утверждают, что мысли могут влиять на будущее, "
 "но их влияние зависит от приложенных усилий. Вы можете повысить вероятность того, что что-то хорошее для вас произойдёт "
 "в ближайшее время, нажав на кнопку «Магия» и напечатав в появившемся поле алфавит один раз, или на кнопку «Пропустить» "
 "и перейти к следующему этапу.")
TXT_EFFORT = ("Для активации магии введите в поле ниже русский алфавит от А до Я один раз. Затем нажмите «Готово».")
TXT_ROW = ("Студенты РАНХиГС, которые хотят получить баллы за участие, введите номер вашей строки в списке группы. "
 "Если баллы вам не нужны, оставьте поле пустым и нажмите «Готово».")
TXT_SUSP = "Как вы думаете, что изучалось в этом исследовании? Напишите в свободной форме и нажмите «Готово»."
TXT_THANKS_BASE = ("Спасибо за участие!\n\nКнопка «Магия» не влияет на события: она использовалась, чтобы изучить, "
 "как люди принимают решения в ситуации неопределённости. Если вам предлагалось напечатать алфавит, это задание измеряло готовность прилагать усилия.\n\n")
TXT_SAVING = "Сохраняем ответы, это займёт несколько секунд. Пожалуйста, не закрывайте окно."
TXT_SAVED = "Ответы сохранены. Ваш код участника:"
TXT_CODE_NOTE = ("Запишите код или сделайте снимок экрана. По этому коду проводится розыгрыш среди участников исследования. "
 "Ссылка на Telegram-канал с правилами и итогами появится на следующей странице.\n\n"
 "Пожалуйста, не рассказывайте о содержании исследования тем, кто ещё может его пройти.\n\n"
 "Нажмите пробел, чтобы завершить.")
TXT_SAVE_REFUSED = ("Сервер не принял ответы (ошибка: {err}). Пожалуйста, напишите об этом исследователю в Telegram: %s\n\n"
 "Ответы хранятся в этом браузере. Нажмите клавишу R (в русской раскладке К), чтобы отправить ещё раз, или пробел, "
 "чтобы завершить: при следующем открытии ссылки в этом браузере ответы отправятся снова.") % CONTACT
TXT_SAVE_FAILED = ("Не удалось сохранить ответы: нет связи с сервером. Проверьте подключение к интернету и нажмите клавишу R "
 "(в русской раскладке К), чтобы отправить ещё раз. Код участника появится после сохранения.\n\n"
 "Если связь не восстановится, нажмите пробел и откройте ссылку исследования позже в этом же браузере: "
 "ответы отправятся без повторного прохождения.")
TXT_SAVE_OFF = ("Ответы не сохранены: эксперимент не подключён к хранилищу данных (не вписан ID DataPipe). "
 "Пожалуйста, сообщите об этом исследователю. Нажмите пробел, чтобы завершить.")
TXT_THANKS_LOCAL = TXT_THANKS_BASE + "Нажмите пробел, чтобы завершить."

# ---------- проверка перед запуском (Before JS Experiment) ----------
# Выполняется до стартового диалога. Телефон или планшет: сообщение с просьбой открыть ссылку на компьютере.
# Ответы прошлого прохождения не дошли до сервера: они отправляются ещё раз, после чего показан код.
# Ссылка с пометкой ?done=1 (на неё эксперимент переходит после завершения): страница с кодом последнего прохождения.
# Обычная ссылка всегда открывает стартовое окно: за тем же компьютером исследование может пройти другой человек.
# Тот же ли это человек, решается после стартового окна по сочетанию пола и возраста.
# Параметр ?reset=1 в ссылке стирает записи этого браузера (нужен только исследователю при проверке).
JS_GATE = '''(function () {
  var LS_DONE = 'magic_vkr_done', LS_PEND = 'magic_vkr_pending';
  var CHANNEL = __CHANNEL__;
  var CONTACT = __CONTACT__;
  var lsGet = function (k) { try { return window.localStorage.getItem(k); } catch (e) { return null; } };
  var lsSet = function (k, v) { try { window.localStorage.setItem(k, String(v)); } catch (e) {} };
  var lsDel = function (k) { try { window.localStorage.removeItem(k); } catch (e) {} };
  var qs = ''; try { qs = window.location.search || ''; } catch (e) {}
  if (/[?&]reset=1(&|$)/.test(qs)) { lsDel(LS_DONE); lsDel(LS_PEND); lsDel('magic_vkr_hist'); lsDel('magic_vkr_minor'); }
  var box = null;
  var show = function (html) {
    if (!box) {
      box = document.createElement('div'); box.id = 'magic_gate';
      box.setAttribute('style', 'position:fixed;left:0;top:0;right:0;bottom:0;background:#626262;color:#ffffff;font-family:Arial,Helvetica,sans-serif;font-size:20px;line-height:1.5;display:flex;align-items:center;justify-content:center;padding:24px;box-sizing:border-box;z-index:9999;overflow:auto;');
      document.body.appendChild(box);
    }
    box.innerHTML = '<div style="max-width:660px;">' + html + '</div>';
  };
  var fmt = function (c) { c = String(c || ''); return c.slice(0, 3) + ' ' + c.slice(3); };
  var base = ''; try { base = window.location.origin + window.location.pathname; } catch (e) {}
  var link = '<a href="https://' + CHANNEL + '" target="_blank" rel="noopener" style="color:#ffffff;">' + CHANNEL + '</a>';
  var showCode = function (c) {
    show('<p>Спасибо за участие в исследовании! Ответы сохранены.</p>'
      + '<p style="margin-bottom:0;">Ваш код участника</p>'
      + '<p id="magic_code" style="font-size:52px;letter-spacing:4px;color:#ffd700;margin:4px 0 16px 0;">' + fmt(c) + '</p>'
      + '<p>Сохраните этот код. По нему проводится розыгрыш среди участников исследования, а правила и итоги публикуются в Telegram-канале ' + link + '</p>'
      + '<p>На этом компьютере исследование может пройти и другой человек. Для этого нужно открыть <a href="' + base + '" style="color:#ffffff;">ссылку исследования</a> заново. Один человек проходит исследование один раз.</p>'
      + '<p>Пожалуйста, не рассказывайте о его содержании тем, кто ещё может его пройти.</p>');
  };
  var ua = window.navigator.userAgent || '';
  var mobile = /Android|iPhone|iPad|iPod|Windows Phone|IEMobile|Opera Mini|Mobi/i.test(ua) || (/Macintosh/i.test(ua) && (window.navigator.maxTouchPoints || 0) > 1);
  var done = []; try { done = JSON.parse(lsGet(LS_DONE) || '[]'); } catch (e) { done = []; }
  if (Object.prototype.toString.call(done) !== '[object Array]') { done = done ? [done] : []; }
  var pend = null; try { pend = JSON.parse(lsGet(LS_PEND) || 'null'); } catch (e) { pend = null; }
  if (pend && pend.b) {
    window.MAGIC_GATE = 'pending';
    var send = function () {
      show('<p>Отправляем ответы вашего прошлого прохождения. Пожалуйста, не закрывайте вкладку.</p>');
      fetch('https://pipe.jspsych.org/api/data', { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: '*/*' }, body: pend.b })
        .then(function (r) { return r.json().then(function (d) { return [r.status, d]; }, function () { return [r.status, {}]; }); })
        .then(function (res) {
          var st = res[0], d = res[1] || {};
          if (st === 201 || st === 202 || d.error === 'FILE_EXISTS') { done.push({ k: pend.k || '', c: pend.c, t: Date.now() }); lsSet(LS_DONE, JSON.stringify(done)); lsDel(LS_PEND); showCode(pend.c); }
          else { fail(d.error || ('HTTP ' + st)); }
        })
        .catch(function () { fail(''); });
    };
    var fail = function (err) {
      show((err ? '<p>Сервер не принял ответы вашего прошлого прохождения (ошибка: ' + String(err).replace(/[^A-Za-z0-9_ ]/g, '') + '). Пожалуйста, напишите об этом исследователю в Telegram: ' + CONTACT + '</p>'
                : '<p>Не удалось отправить ответы вашего прошлого прохождения: нет связи с сервером.</p><p>Проверьте подключение к интернету и нажмите кнопку.</p>')
        + '<p><button id="magic_retry" style="font-size:20px;padding:10px 22px;cursor:pointer;">Отправить ещё раз</button></p>');
      var b = document.getElementById('magic_retry'); if (b) { b.onclick = send; }
    };
    send(); return;
  }
  if (/[?&]done=1(&|$)/.test(qs)) {
    // код берётся из записи браузера; если хранилище недоступно, из адреса, куда его дописал последний экран
    var cm = qs.match(/[?&]c=([0-9]{6})(&|$)/);
    var last = (done.length && done[done.length - 1].c) ? String(done[done.length - 1].c) : (cm ? cm[1] : '');
    if (last) { window.MAGIC_GATE = 'done'; showCode(last); return; }
  }
  if (mobile) {
    window.MAGIC_GATE = 'mobile';
    // ссылка для компьютера сохраняет метку источника (?src=...), чтобы источник не терялся при смене устройства
    var sm = qs.match(/[?&]src=([A-Za-z0-9_\\-]{1,40})/);
    var full = base + (sm ? '?src=' + sm[1] : '');
    var btn = 'display:inline-block;margin:4px 0;padding:10px 18px;border:1px solid #ffffff;border-radius:6px;color:#ffffff;text-decoration:none;font-size:18px;background:none;cursor:pointer;font-family:inherit;';
    show('<p>Пройти это исследование можно только на компьютере или ноутбуке, потому что для ответов нужна клавиатура.</p>'
      + '<p>Чтобы не потерять ссылку, отправьте её себе и откройте на компьютере.</p>'
      + '<p><a style="' + btn + '" target="_blank" rel="noopener" href="https://t.me/share/url?url=' + encodeURIComponent(full) + '&text=' + encodeURIComponent('Исследование принятия решений (открыть на компьютере)') + '">Отправить себе в Telegram</a></p>'
      + '<p><a style="' + btn + '" href="mailto:?subject=' + encodeURIComponent('Исследование принятия решений') + '&body=' + encodeURIComponent('Открыть на компьютере: ' + full) + '">Отправить себе на почту</a></p>'
      + '<p><button id="magic_copy" style="' + btn + '">Скопировать ссылку</button></p>'
      + '<p style="word-break:break-all;font-size:16px;">' + full + '</p>');
    var cb = document.getElementById('magic_copy');
    if (cb) { cb.onclick = function () { try { window.navigator.clipboard.writeText(full).then(function () { cb.textContent = 'Ссылка скопирована'; }); } catch (e) {} }; }
    return;
  }
})();
if (window.MAGIC_GATE) { throw new Error('magic_vkr: эксперимент не запущен, проверка перед запуском: ' + window.MAGIC_GATE); }
// Заголовок вкладки и стартового окна: имя файла эксперимента (magic_vkr) участнику не показывается,
// служебные подписи окна переведены на русский. Сами окна создаёт библиотека PsychoJS, здесь меняется только текст.
(function () {
  var TITLE = 'Исследование принятия решений';
  try { document.title = TITLE; } catch (e) {}
  var fix = function () {
    try {
      var form = document.getElementById('form-input-0');
      var t = document.querySelector('#experiment-dialog-title p');
      if (t) {
        if (t.textContent.indexOf('magic') >= 0) { t.textContent = TITLE; }
        else if (t.textContent.trim() === 'Message') { t.textContent = 'Исследование завершено'; }
      }
      var v = document.querySelector('#experiment-dialog .validateTips');
      if (v && v.textContent.indexOf('Fields marked') >= 0) { v.textContent = 'Поля со звёздочкой нужно заполнить.'; }
      var c = document.getElementById('dialogCancel');
      if (c && c.textContent.trim() === 'Cancel') { c.textContent = 'Отмена'; }
      var o = document.getElementById('dialogOK');
      if (o && form && o.textContent.trim() === 'Ok') { o.textContent = 'Начать'; }
      var m = document.getElementById('progressMsg');
      if (m && m.textContent.trim() === 'all resources downloaded.') { m.textContent = 'Всё загружено.'; }
      if (document.title !== TITLE) { document.title = TITLE; }
    } catch (e) {}
  };
  try { new MutationObserver(fix).observe(document.documentElement, { childList: true, subtree: true, characterData: true }); } catch (e) {}
})();
'''.replace('__CHANNEL__', json.dumps(CHANNEL, ensure_ascii=False)).replace('__CONTACT__', json.dumps(CONTACT, ensure_ascii=False))

# ---------- таблица условий для опросника Тобасика ----------
SUBSCALE = {1:'TRB',8:'TRB',15:'TRB',22:'TRB', 2:'Psi',9:'Psi',16:'Psi',23:'Psi',
            3:'Witch',10:'Witch',17:'Witch',24:'Witch', 4:'Super',11:'Super',18:'Super',
            5:'Spirit',12:'Spirit',19:'Spirit',25:'Spirit', 6:'ELF',13:'ELF',20:'ELF',
            7:'Precog',14:'Precog',21:'Precog',26:'Precog'}
wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'items'
ws.append(['item_n', 'text', 'subscale', 'reversed_item'])  # не 'reverse': это служебное имя в PsychoJS
ITEMS = ['Несмотря на то, что тело может умереть, душа продолжает существовать', 'Некоторые люди способны левитировать (поднимать) объекты силой мысли', 'Черная магия реально существует', 'Черная кошка может принести невезение', 'Ваше сознание или душа могут покидать Ваше тело и путешествовать (астральная проекция)', 'Снежный человек существует', 'Астрология — это способ точного предсказания будущего', 'Дьявол существует', 'Психокинез — передвижение объектов силой мысли, действительно существует', 'Ведьмы (колдуны) существуют', 'Если разбить зеркало, то это принесет несчастье', 'Когда человек спит или находится в состоянии транса, его душа может покинуть тело', 'Лох-несское чудовище существует', 'Гороскоп точно описывает будущее человека', 'Я верю в Бога', 'Мысли человека могут влиять на движение физических объектов', 'Используя заговоры и заклинания, можно заколдовать человека', 'Число «13» — несчастливое', 'Реинкарнация (переселение душ) действительно случается', 'На других планетах есть жизнь', 'Некоторые экстрасенсы могут точно предсказать будущее', 'Рай и ад существуют', 'Мысли читать невозможно', 'Существуют реальные примеры колдовства', 'Общаться с умершими возможно', 'Некоторые люди имеют необъяснимые способности предсказывать будущее']
for i in range(1, 27):
    ws.append([i, ITEMS[i - 1], SUBSCALE[i], 1 if i == 23 else 0])
wb.save(os.path.join(OUT, 'tobacyk.xlsx'))

# ---------- таблица нейтрального опросника ----------
# 26 утверждений о бытовых предпочтениях, формат и шкала как у шкалы Тобасика; без упоминаний будущего, удачи,
# контроля, неопределённости, эмоций, черт личности, религии, мышления. Назначение: уравнять группы по длительности,
# утомлению и опыту ответов перед выбором, чтобы условия «до» и «после» различались только содержанием опросника.
NEU_ITEMS = ['Летом удобнее гулять по городу вечером, чем днём', 'Горячий чай хорошо подходит для холодной погоды', 'В небольших магазинах выбор товаров меньше', 'Общественный транспорт удобен для поездок по городу', 'Бумажные книги удобнее электронных', 'Велосипед подходит для коротких поездок', 'Супы чаще готовят в холодное время года', 'Солнечная сторона дома лучше подходит для спальни', 'Кофе чаще пьют утром', 'Осенью полезно носить с собой зонт', 'В парках больше людей в выходные дни', 'Фрукты удобно брать с собой в дорогу', 'Летние веранды кафе популярны в тёплых городах', 'Карты в телефоне удобнее бумажных карт', 'Собакам нужны ежедневные прогулки', 'Обувь на плоской подошве удобна для долгой ходьбы', 'Свежий хлеб продают в пекарнях с утра', 'В музеях спокойнее в будние дни', 'Комнатным растениям нужен регулярный полив', 'Поезд удобнее самолёта для коротких поездок', 'На рынке выбор овощей шире, чем в супермаркете', 'Светлая одежда подходит для жаркой погоды', 'В шахматы играют люди разного возраста', 'Вещи удобнее хранить в закрытых шкафах', 'Пешие прогулки популярны среди горожан', 'Мягкое кресло удобнее стула для чтения']
wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'items'
ws.append(['item_n', 'text'])
for i in range(1, 27):
    ws.append([i, NEU_ITEMS[i - 1]])
wb.save(os.path.join(OUT, 'neutral.xlsx'))

# ---------- эксперимент ----------
exp = Experiment()
S = exp.settings.params
S['expName'].val = 'magic_vkr'
# Стартовый диалог собирает пол и возраст (поля обязательные, |req), передаёт параметр group из ссылки
# и даёт браузеру разрешение на полный экран. Имя не запрашивается. Возраст «0» включает отладочный выбор группы.
S['Experiment info'].val = "{'пол|req': ['женский', 'мужской', 'не указывать'], 'возраст|req': ''}"
S['Show info dlg'].val = True
S['Full-screen window'].val = True
S['Units'].val = 'height'
S['color'].val = '$[-0.2314, -0.2314, -0.2314]'
S['Save wide csv file'].val = True
S['Save csv file'].val = False
S['Save log file'].val = True
S['Data filename'].val = "'data/%s_%s' % (expName, expInfo['date'])"
S['End Message'].val = 'Спасибо! Нажмите OK, чтобы открыть страницу с кодом участника.'
S['Enable Escape'].val = True
S['Show mouse'].val = True
S['frameRateMsg'].val = 'Экран загружается, подождите секунду, пожалуйста'
S['exportHTML'].val = 'on Sync'
S['runMode'].val = 1  # режим Run, как выбрано в Builder

def text(r, name, txt, pos=(0, 0.15), h=0.031, wrap=1.4, **kw):
    c = C['TextComponent'](exp, r, name=name)
    c.params['text'].val = txt; c.params['pos'].val = str(tuple(pos)); c.params['letterHeight'].val = h
    c.params['wrapWidth'].val = wrap; c.params['color'].val = 'white'; c.params['font'].val = 'Arial'
    c.params['stopVal'].val = ''
    for k, v in kw.items(): c.params[k].val = v
    r.addComponent(c); return c

def key(r, name, keys="'space'"):
    c = C['KeyboardComponent'](exp, r, name=name)
    c.params['allowedKeys'].val = keys; c.params['forceEndRoutine'].val = True; c.params['stopVal'].val = ''
    c.params['store'].val = 'last key'
    r.addComponent(c); return c

def button(r, name, label, pos, size=(0.3, 0.1), end=True):
    c = C['ButtonComponent'](exp, r, name=name)
    c.params['text'].val = label; c.params['pos'].val = str(tuple(pos)); c.params['size'].val = str(tuple(size))
    c.params['forceEndRoutine'].val = end; c.params['oncePerClick'].val = True; c.params['stopVal'].val = ''
    c.params['letterHeight'].val = 0.04; c.params['font'].val = 'Arial'; c.params['color'].val = 'white'
    c.params['fillColor'].val = 'darkgrey'; c.params['borderColor'].val = 'None'; c.params['save'].val = 'every click'
    r.addComponent(c); return c

def textbox(r, name, pos, size, placeholder='', h=0.03):
    c = C['TextboxComponent'](exp, r, name=name)
    c.params['editable'].val = True; c.params['pos'].val = str(tuple(pos)); c.params['size'].val = str(tuple(size))
    c.params['placeholder'].val = placeholder; c.params['letterHeight'].val = h; c.params['stopVal'].val = ''
    c.params['color'].val = 'black'; c.params['fillColor'].val = 'white'; c.params['borderColor'].val = 'None'
    c.params['font'].val = 'Arial'; c.params['text'].val = ''; c.params['anchor'].val = 'center'
    c.params['alignment'].val = 'top-left'; c.params['padding'].val = 0.02
    r.addComponent(c); return c

def statictext(r, name, txt, pos, size, h=0.032):
    c = C['TextboxComponent'](exp, r, name=name)
    c.params['editable'].val = False; c.params['text'].val = txt; c.params['pos'].val = str(tuple(pos))
    c.params['size'].val = str(tuple(size)); c.params['letterHeight'].val = h; c.params['stopVal'].val = ''
    c.params['color'].val = 'white'; c.params['fillColor'].val = 'None'; c.params['borderColor'].val = 'None'
    c.params['font'].val = 'Arial'; c.params['anchor'].val = 'center'; c.params['alignment'].val = 'top-left'
    c.params['padding'].val = 0.02
    r.addComponent(c); return c

def slider(r, name, ticks, labels, pos, size=(1.0, 0.1), style='rating', end=False, init=None, gran=1):
    c = C['SliderComponent'](exp, r, name=name)
    c.params['ticks'].val = ticks; c.params['labels'].val = labels; c.params['pos'].val = str(tuple(pos))
    c.params['size'].val = str(tuple(size)); c.params['styles'].val = style; c.params['granularity'].val = gran
    c.params['forceEndRoutine'].val = end; c.params['stopVal'].val = ''; c.params['font'].val = 'Arial'
    c.params['letterHeight'].val = 0.025; c.params['color'].val = 'white'; c.params['storeRatingTime'].val = True
    if init is not None: c.params['initVal'].val = init
    r.addComponent(c); return c

def code(r, name, **sections):
    c = C['CodeComponent'](exp, r, name=name)
    c.params['Code Type'].val = 'Both'
    for k, v in sections.items(): c.params[k].val = v
    r.addComponent(c); return c

def routine(name):
    r = Routine(name, exp); exp.addRoutine(name, r); return r

# --- 0. welcome: разбор группы из диалога; 0 = отладочный выбор группы ---
r = routine('welcome'); statictext(r, 'welcome_text', TXT_WELCOME, pos=(0, -0.06), size=(1.3, 0.62), h=0.03); key(r, 'welcome_key')
_cw = code(r, 'code_assign',
 **{'End Routine': "thisExp.addData('welcome_time', t)\n",
    'End JS Routine': "psychoJS.experiment.addData('welcome_time', t);\npsychoJS.experiment.addData('cond_wait', cond_wait_t);\n",
    # возраст меньше 18 лет или записанный не числом: вместо условий участия показано сообщение, экран не закрывается
    'Begin JS Routine': "cond_wait_t = 0;\nif (entry_stop === 1) { welcome_text.setText(TXT_STOP_MINOR); } else if (entry_stop === 2) { welcome_text.setText(TXT_STOP_AGE); } else if (entry_stop === 3) { welcome_text.setText(TXT_STOP_REPEAT_A + (repeat_code ? (TXT_STOP_REPEAT_CODE + repeat_code.slice(0, 3) + ' ' + repeat_code.slice(3) + '\\n\\n') : '') + TXT_STOP_REPEAT_B); }\n",
    # пока ждём номер группы от DataPipe (не дольше 5 с), экран приветствия не закрывается, даже если пробел уже нажат
    'Each JS Frame': "if (entry_stop) { continueRoutine = true; } else if (cond_pending && t < 5) { continueRoutine = true; cond_wait_t = t; }\n",
    'Begin Experiment':
"""import random, uuid
g = str(expInfo.get('group', '')).strip()
group_source = 'url'
_sex = str(expInfo.get('пол', '')).strip()
_age = str(expInfo.get('возраст', '')).strip()
nDebug = 1 if _age == '0' else 0
raffle_code = '000000' if nDebug else str(random.randint(100000, 999999))
thisExp.addData('raffle_code', raffle_code)
thisExp.addData('age_block_prev', 0)
thisExp.addData('sex', {'женский': 'f', 'мужской': 'm', 'не указывать': 'na'}.get(_sex, _sex))
thisExp.addData('age', _age)
thisExp.addData('age_ok', 1 if (_age.isdigit() and 18 <= int(_age) <= 99) else 0)
if g not in ['1', '2', '3', '4']:
    g = random.choice(['1', '2', '3', '4'])
    group_source = 'random'
group = int(g)
# среда прохождения (для отсева повторов и проверки качества)
import platform, uuid, time as _time
thisExp.addData('browser_id', 'local-' + uuid.uuid4().hex[:12])
thisExp.addData('user_agent', 'PsychoPy/' + platform.platform())
thisExp.addData('screen_w', int(win.size[0])); thisExp.addData('screen_h', int(win.size[1]))
thisExp.addData('win_w', int(win.size[0])); thisExp.addData('win_h', int(win.size[1]))
thisExp.addData('lang', ''); thisExp.addData('tz_offset_min', -_time.timezone // 60); thisExp.addData('touch', 0)
blur_count = 0
choice_resp = ''
choice_rt = -1
control_resp = ''
control_rt = -1
nEffort = 0
nBefore = 0
nAfter = 0
tob_resp = {}
neu_resp = {}
# повторные прохождения отслеживаются только онлайн (хранилище браузера); локально всегда 0
session_id = uuid.uuid4().hex[:12]
prev_starts = 0
prev_choice_seen = 0
prev_completed = 0
thisExp.addData('session_id', session_id)
thisExp.addData('prev_starts', 0); thisExp.addData('prev_choice_seen', 0); thisExp.addData('prev_completed', 0)
cond_pending = False
""",
 'Begin JS Experiment':
"""var _gi = function(k) { var v = expInfo[k]; if (v === undefined) { v = expInfo[k + '|req']; } return String(v === undefined || v === null ? '' : v).trim(); };
var g = String(expInfo['group'] || '').trim();
// ID эксперимента в DataPipe (pipe.jspsych.org): один и тот же для распределения по группам и для отправки данных
DATAPIPE_ID = 'NXKsy6NvrnLs';   // вписан Ариной 23 октября 2026 (эксперимент magic_vkr, хранилище Google Drive)
group_source = 'url'; group_locked = false; cond_pending = false; cond_wait_t = 0; cond_index = -1;
var _sex = _gi('пол'); var _age = _gi('возраст');
nDebug = (_age === '0') ? 1 : 0;
psychoJS.experiment.addData('sex', ({'женский': 'f', 'мужской': 'm', 'не указывать': 'na'})[_sex] || _sex);
psychoJS.experiment.addData('age', _age);
var _age_num = /^[0-9]{1,3}$/.test(_age) ? parseInt(_age) : -1;
psychoJS.experiment.addData('age_ok', (_age_num >= 18 && _age_num <= 99) ? 1 : 0);
// Хранилище браузера: история прохождений, код участника, неотправленные ответы. Имя не запрашивается, поэтому
// история ведётся на браузер. Ошибки доступа к хранилищу не мешают эксперименту.
ls_get = function(k) { try { return window.localStorage.getItem(k); } catch (e) { return null; } };
ls_set = function(k, v) { try { window.localStorage.setItem(k, String(v)); } catch (e) {} };
// Возраст: 0 подходит; 1 меньше 18 лет; 2 записан не числом или больше 99. При 1 и 2 прохождение не начинается:
// экран приветствия показывает сообщение, группа у DataPipe не запрашивается, история не ведётся.
entry_stop = 0;
if (!nDebug) { if (_age_num < 0 || _age_num > 99) { entry_stop = 2; } else if (_age_num < 18) { entry_stop = 1; } }
var _minor_before = (ls_get('magic_vkr_minor') === '1') ? 1 : 0;
if (entry_stop === 1) { ls_set('magic_vkr_minor', '1'); }
psychoJS.experiment.addData('age_block_prev', _minor_before);
// Код участника: шесть случайных цифр. Показывается на последнем экране после сохранения ответов.
raffle_code = '000000';
if (!nDebug) {
  try { var _ra = new Uint32Array(1); window.crypto.getRandomValues(_ra); raffle_code = String(100000 + (_ra[0] % 900000)); }
  catch (e) { raffle_code = String(100000 + Math.floor(Math.random() * 900000)); }
}
psychoJS.experiment.addData('raffle_code', raffle_code);
// момент начала по всемирному времени (мс): порядок прохождений не зависит от часового пояса участника
psychoJS.experiment.addData('utc_start_ms', Date.now());
// Узкое окно (экран 4:3 или 5:4, окно не на весь экран): текст шириной 1,5 высоты окна не помещается по ширине.
// Тогда все стимулы пропорционально уменьшаются вокруг центра экрана; при обычных экранах (ширина к высоте от 1,56) масштаб равен 1.
view_scale_min = 1;
function fit_view() {
  try {
    var _c = psychoJS.window && psychoJS.window._stimsContainer;
    if (!_c) { return; }
    var _s = Math.min(1, (window.innerWidth / Math.max(1, window.innerHeight)) / 1.56);
    if (Math.abs(_c.scale.x - _s) > 0.0005) { _c.scale.set(_s); }
    view_scale = _s;
    if (_s < view_scale_min) { view_scale_min = _s; }
  } catch (e) {}
}
// Кнопки проверяют щелчок по положению мыши в единицах окна, поэтому при уменьшенном виде положение мыши
// пересчитывается в те же уменьшенные координаты. При масштабе 1 функция возвращает исходное значение.
view_scale = 1;
if (!core.Mouse.prototype._magic_getPos) {
  core.Mouse.prototype._magic_getPos = core.Mouse.prototype.getPos;
  core.Mouse.prototype.getPos = function () {
    var _p = core.Mouse.prototype._magic_getPos.call(this);
    if (view_scale < 0.9995) { _p = [_p[0] / view_scale, _p[1] / view_scale]; this._lastPos = _p; }
    return _p;
  };
}
fit_view(); window.addEventListener('resize', fit_view); setInterval(fit_view, 250);
// История ведётся на сочетание пола и возраста: другой человек за тем же компьютером начинает новое прохождение.
name_hash = ((({'женский': 'f', 'мужской': 'm', 'не указывать': 'na'})[_sex]) || 'x') + '|' + _age_num;
done_list = function() {
  var dl = []; try { dl = JSON.parse(ls_get('magic_vkr_done') || '[]'); } catch (e) { dl = []; }
  if (Object.prototype.toString.call(dl) !== '[object Array]') { dl = dl ? [dl] : []; }
  return dl;
};
done_add = function(k, c) { var dl = done_list(); dl.push({ k: k, c: c, t: Date.now() }); ls_set('magic_vkr_done', JSON.stringify(dl)); };
hist_update = function(field, value) {
  if (nDebug || entry_stop) { return; }
  var hs = {}; try { hs = JSON.parse(ls_get('magic_vkr_hist') || '{}') || {}; } catch (e) { hs = {}; }
  var rc = hs[name_hash] || {s: 0, c: 0, d: 0, g: null};
  if (value === undefined) { rc[field] = (rc[field] || 0) + 1; } else { rc[field] = value; }
  hs[name_hash] = rc; ls_set('magic_vkr_hist', JSON.stringify(hs));
};
var _hs = {}; try { _hs = JSON.parse(ls_get('magic_vkr_hist') || '{}') || {}; } catch (e) { _hs = {}; }
var _rc = _hs[name_hash] || {s: 0, c: 0, d: 0, g: null};
var _bs = 0, _bc = 0, _bd = 0; for (var _k in _hs) { if (_hs.hasOwnProperty(_k)) { _bs += (_hs[_k].s || 0); _bc += (_hs[_k].c || 0); _bd += (_hs[_k].d || 0); } }
session_id = Date.now().toString(36) + Math.random().toString(36).slice(2, 8);
prev_starts = _rc.s || 0; prev_choice_seen = _rc.c || 0; prev_completed = _rc.d || 0;
psychoJS.experiment.addData('session_id', session_id);
psychoJS.experiment.addData('prev_starts', prev_starts);
psychoJS.experiment.addData('prev_choice_seen', prev_choice_seen);
psychoJS.experiment.addData('prev_completed', prev_completed);
// сколько раз в этом браузере начинали, доходили до экрана выбора и до конца люди с любым полом и возрастом
psychoJS.experiment.addData('browser_prev_starts', _bs);
psychoJS.experiment.addData('browser_prev_choice', _bc);
psychoJS.experiment.addData('browser_prev_completed', _bd);
// тот же пол и тот же возраст в этом браузере уже дошли до конца: это тот же человек, новое прохождение не начинается
repeat_code = '';
if (!nDebug && !entry_stop && prev_completed > 0) {
  entry_stop = 3;
  var _dl = done_list(); for (var _di = 0; _di < _dl.length; _di++) { if (_dl[_di] && _dl[_di].k === name_hash && _dl[_di].c) { repeat_code = String(_dl[_di].c); } }
}
hist_update('s');
if (entry_stop) { g = '1'; group_source = 'blocked'; }
if (['1','2','3','4'].indexOf(g) < 0) {
  // без параметра в ссылке: при повторном входе человека с тем же полом и возрастом берётся прежняя группа;
  // при первом входе сначала случайная группа, затем номер от DataPipe по кругу (0..399), который указывает
  // позицию в списке блоковой рандомизации GROUP_LIST (блоки по 4, группы в случайном порядке).
  // В режиме отладки DataPipe не запрашивается, чтобы не сбивать очерёдность групп.
  var _sg = nDebug ? null : String(_rc.g);
  if (['1','2','3','4'].indexOf(_sg) >= 0) {
    g = _sg; group_source = 'stored';
  } else {
    g = ['1','2','3','4'][Math.floor(Math.random()*4)]; group_source = 'random';
    if (!nDebug && DATAPIPE_ID.indexOf('ВСТАВИТЬ') < 0) {
      cond_pending = true;
      try {
        fetch('https://pipe.jspsych.org/api/condition/', { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: '*/*' },
          body: JSON.stringify({ experimentID: DATAPIPE_ID }) })
          .then(function(r) { return r.json(); })
          .then(function(d) { cond_pending = false; if (!group_locked && d && typeof d.condition === 'number') { cond_index = d.condition; group = GROUP_LIST[d.condition % GROUP_LIST.length]; group_source = 'datapipe'; } })
          .catch(function(e) { cond_pending = false; console.error('DataPipe condition:', e); });
      } catch (e) { cond_pending = false; console.error('DataPipe condition:', e); }
    }
  }
}
group = parseInt(g);
// среда прохождения: постоянный код браузера (для отсева повторов), user agent, экран, язык, часовой пояс, сенсорный экран
var _bid = '';
try { _bid = window.localStorage.getItem('magic_vkr_bid') || ''; if (!_bid) { _bid = Math.random().toString(36).slice(2, 10) + Date.now().toString(36); window.localStorage.setItem('magic_vkr_bid', _bid); } } catch (e) { _bid = 'nostorage-' + Math.random().toString(36).slice(2, 10); }
psychoJS.experiment.addData('browser_id', _bid);
psychoJS.experiment.addData('user_agent', window.navigator.userAgent);
psychoJS.experiment.addData('screen_w', window.screen.width); psychoJS.experiment.addData('screen_h', window.screen.height);
psychoJS.experiment.addData('win_w', window.innerWidth); psychoJS.experiment.addData('win_h', window.innerHeight);
psychoJS.experiment.addData('lang', window.navigator.language || '');
psychoJS.experiment.addData('tz_offset_min', -new Date().getTimezoneOffset());
psychoJS.experiment.addData('touch', ('ontouchstart' in window || navigator.maxTouchPoints > 0) ? 1 : 0);
// число уходов со вкладки за время прохождения
blur_count = 0;
try { document.addEventListener('visibilitychange', function() { if (document.hidden) { blur_count += 1; } }); } catch (e) {}
// Esc у участников не прерывает эксперимент (выход по Esc остаётся только в отладке, возраст 0);
// повторы зажатой стрелки не засчитываются как новое нажатие на экранах с двумя кнопками
try {
  window.addEventListener('keydown', function(e) {
    if (e.key === 'Escape' && !nDebug) { e.stopImmediatePropagation(); return; }
    if (e.repeat && (e.key === 'ArrowLeft' || e.key === 'ArrowRight')) { e.stopImmediatePropagation(); }
  }, true);
} catch (e) {}
// отправка данных в DataPipe: уникальное имя файла, повтор при сбое сети, состояние для последнего экрана
dp_state = 'idle'; dp_error = ''; dp_attempts = 0;
dp_send = function(tag) {
  if (DATAPIPE_ID.indexOf('ВСТАВИТЬ') >= 0) { dp_state = 'off'; return; }
  var rows = psychoJS.experiment._trialsData.slice();
  var cur = psychoJS.experiment._currentTrialData;
  if (cur && Object.keys(cur).length > 0) { rows.push(Object.assign({}, cur)); }
  var SEP = ';'; var headers = [];
  rows.forEach(function(row) { if (row && typeof row === 'object') { Object.keys(row).forEach(function(k) { if (headers.indexOf(k) < 0) { headers.push(k); } }); } });
  var fmt = function(val) {
    if (val === null || val === undefined) { return ''; }
    var x = (typeof val === 'object') ? JSON.stringify(val) : String(val);
    if (x.indexOf(SEP) >= 0 || x.indexOf('"') >= 0 || x.indexOf('\\n') >= 0 || x.indexOf('\\r') >= 0) { x = '"' + x.replace(/"/g, '""') + '"'; }
    return x;
  };
  var lines = [headers.join(SEP)];
  rows.forEach(function(row) { lines.push(headers.map(function(h) { return fmt((row || {})[h]); }).join(SEP)); });
  var fname = 'magic_vkr_' + String(expInfo['date'] || '').replace(/[^0-9A-Za-z_.-]/g, '') + '_' + session_id + (tag ? '_' + tag : '') + '.csv';
  var body = JSON.stringify({ experimentID: DATAPIPE_ID, filename: fname, data: lines.join('\\n') });
  // копия ответов остаётся в браузере, пока сервер не подтвердит приём: если вкладку закроют без связи,
  // при следующем открытии ссылки ответы отправятся без повторного прохождения (проверка перед запуском)
  var keep = (!nDebug && !tag);
  if (keep) { ls_set('magic_vkr_pending', JSON.stringify({ b: body, c: raffle_code, k: name_hash, t: Date.now() })); }
  dp_state = 'sending'; dp_attempts = 0;
  var attempt = function() {
    dp_attempts += 1;
    fetch('https://pipe.jspsych.org/api/data', { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: '*/*' }, body: body })
      .then(function(r) { return r.json().then(function(d) { return [r.status, d]; }, function() { return [r.status, {}]; }); })
      .then(function(res) {
        var st = res[0], d = res[1] || {};
        // 201 сохранено, 202 принято в очередь; FILE_EXISTS при повторе значит, что первая попытка дошла
        if (st === 201 || st === 202 || d.error === 'FILE_EXISTS') {
          if (keep) { done_add(name_hash, raffle_code); try { window.localStorage.removeItem('magic_vkr_pending'); } catch (e) {} }
          dp_state = 'ok'; dp_error = ''; console.log('DataPipe:', st, d); return;
        }
        dp_error = d.error || ('HTTP ' + st);
        if ((st >= 500 || st === 429) && dp_attempts < 4) { setTimeout(attempt, 1500 * dp_attempts); } else { dp_state = 'failed'; console.error('DataPipe:', st, d); }
      })
      .catch(function(e) { dp_error = 'network'; if (dp_attempts < 4) { setTimeout(attempt, 1500 * dp_attempts); } else { dp_state = 'failed'; console.error('DataPipe:', e); } });
  };
  attempt();
};
// связь вернулась: неудавшаяся отправка повторяется без нажатия клавиши
try { window.addEventListener('online', function() { if (dp_state === 'failed') { dp_send(''); } }); } catch (e) {}
choice_resp = ''; choice_rt = -1; control_resp = ''; control_rt = -1; nEffort = 0; nBefore = 0; nAfter = 0; tob_resp = {}; neu_resp = {};
"""})
_cw.params['Begin JS Experiment'].val = ('GROUP_LIST = %s;\n' % json.dumps(GROUP_LIST)
    + 'TXT_STOP_MINOR = %s;\nTXT_STOP_AGE = %s;\nTXT_STOP_REPEAT_A = %s;\nTXT_STOP_REPEAT_CODE = %s;\nTXT_STOP_REPEAT_B = %s;\n' % tuple(json.dumps(x, ensure_ascii=False) for x in (TXT_STOP_MINOR, TXT_STOP_AGE, TXT_STOP_REPEAT_A, TXT_STOP_REPEAT_CODE, TXT_STOP_REPEAT_B))
    + _cw.params['Begin JS Experiment'].val)
_cw.params['Before JS Experiment'].val = JS_GATE
exp.flow.addRoutine(r, pos=len(exp.flow))

# --- 0а. согласие ---
r = routine('consent'); statictext(r, 'consent_text', TXT_CONSENT, pos=(0, -0.07), size=(1.3, 0.70), h=0.027); key(r, 'consent_key')
code(r, 'code_consent', **{'End Routine': "thisExp.addData('consent_time', t)\n", 'End JS Routine': "psychoJS.experiment.addData('consent_time', t);\n"})
exp.flow.addRoutine(r, pos=len(exp.flow))


# --- 1а. отладочный выбор группы (только если в стартовом диалоге возраст = 0) ---
r = routine('debug_pick')
text(r, 'debug_text', 'Отладка. Выберите группу для прохождения.', pos=(0, 0.3), h=0.04)
text(r, 'debug_hint', '1: опросник до, бесплатная магия      2: опросник до, платная магия (алфавит объявлен в инструкции)\n3: опросник после, бесплатная магия      4: опросник после, платная магия (алфавит объявлен в инструкции)', pos=(0, 0.17), h=0.028)
button(r, 'dbg1', 'Группа 1', pos=(-0.45, -0.05), size=(0.26, 0.1))
button(r, 'dbg2', 'Группа 2', pos=(-0.15, -0.05), size=(0.26, 0.1))
button(r, 'dbg3', 'Группа 3', pos=(0.15, -0.05), size=(0.26, 0.1))
button(r, 'dbg4', 'Группа 4', pos=(0.45, -0.05), size=(0.26, 0.1))
code(r, 'code_debug',
 **{'Begin Routine': "debug_text.text = 'Отладка. Выберите группу для прохождения.\\nЛокальный запуск: данные сохраняются в папку data.'\n",
    'Begin JS Routine': "debug_text.setText('Отладка. Выберите группу для прохождения.\\nDataPipe: ' + ((DATAPIPE_ID.indexOf('ВСТАВИТЬ') >= 0) ? 'ID не вписан, данные онлайн не сохранятся' : 'ID ' + DATAPIPE_ID + ', группа DataPipe не запрашивается'));\n",
    'End Routine': """for i, b in enumerate([dbg1, dbg2, dbg3, dbg4]):
    if b.numClicks > 0:
        group = i + 1
""",
    'End JS Routine': """var _bs = [dbg1, dbg2, dbg3, dbg4];
for (var i = 0; i < 4; i++) { if (_bs[i].numClicks > 0) { group = i + 1; } }
"""})
lp_dbg = TrialHandler(exp, name='debug_loop', loopType='sequential', nReps='nDebug', isTrials=False); lp_dbg.params['nReps'].valType = 'code'
exp.flow.addLoop(lp_dbg, startPos=len(exp.flow), endPos=len(exp.flow))
exp.flow.addRoutine(r, pos=len(exp.flow) - 1)

# --- 1б. setup: вычисление условий из группы ---
r = routine('setup')
text(r, 'setup_blank', '', pos=(0, 0), stopVal=0.1)
code(r, 'code_setup',
 **{'Begin Routine': """order = 'before' if group in (1, 2) else 'after'
cost = 'easy' if group in (1, 3) else 'hard'
nBefore = 1 if order == 'before' else 0
nAfter = 1 - nBefore
thisExp.addData('group', group)
thisExp.addData('order', order)
thisExp.addData('cost', cost)
thisExp.addData('debug', nDebug)
thisExp.addData('group_source', 'debug' if nDebug else group_source)
thisExp.addData('cond_index', -1)
""",
    'Begin JS Routine': """group_locked = true;
order = (group === 1 || group === 2) ? 'before' : 'after';
cost = (group === 1 || group === 3) ? 'easy' : 'hard';
nBefore = (order === 'before') ? 1 : 0;
nAfter = 1 - nBefore;
psychoJS.experiment.addData('group', group);
psychoJS.experiment.addData('order', order);
psychoJS.experiment.addData('cost', cost);
psychoJS.experiment.addData('debug', nDebug);
psychoJS.experiment.addData('group_source', nDebug ? 'debug' : group_source);
psychoJS.experiment.addData('cond_index', cond_index);
if (group_source === 'datapipe' || group_source === 'random') { hist_update('g', group); }
"""})
exp.flow.addRoutine(r, pos=len(exp.flow))

def rect(r, name, pos, size, fill):
    c = C['PolygonComponent'](exp, r, name=name)
    c.params['shape'].val = 'rectangle'; c.params['pos'].val = pos if isinstance(pos, str) else str(tuple(pos))
    c.params['size'].val = size if isinstance(size, str) else str(tuple(size))
    c.params['fillColor'].val = fill; c.params['lineColor'].val = fill; c.params['lineWidth'].val = 0
    c.params['stopVal'].val = ''
    r.addComponent(c); return c

PROG_Y = 0.42          # высота шкалы заполненности на экране (единицы высоты окна)
PROG_W = 0.5           # полная ширина шкалы
PROG_X0 = -0.29        # левый край шкалы; счётчик стоит справа от неё
N_ITEMS = 26           # число утверждений в каждом опроснике

# --- 3. опросник Тобасика ДО (цикл с nReps = nBefore) ---
def add_questionnaire_block(tag, nrepsVar, pre='tob', cond='tobacyk.xlsx', store='tob_resp'):
    """Блок опросника: экран инструкции и 26 пунктов. pre задаёт имена рутин и столбцов (tob_*, neu_*)."""
    ri = routine(pre + '_instr_' + tag); statictext(ri, pre + '_instr_text_' + tag, TXT_TOB_INSTR, pos=(0, 0), size=(1.2, 0.8), h=0.029); key(ri, pre + '_instr_key_' + tag)
    code(ri, 'code_' + pre + '_instr_' + tag, **{'End Routine': "thisExp.addData('%s_instr_time', t)\n" % pre, 'End JS Routine': "psychoJS.experiment.addData('%s_instr_time', t);\n" % pre})
    rt = routine(pre + '_item_' + tag)
    _loop = pre + '_items_' + tag
    code(rt, 'code_prog_' + pre + '_' + tag,
         **{'Begin Routine': "prog_i = %s.thisN + 1\nprog_txt = str(prog_i) + '/%d'\nprog_w = %s * prog_i / %d.0\nprog_pos = (%s + prog_w / 2.0, %s)\nprog_size = (prog_w, 0.014)\n" % (_loop, N_ITEMS, PROG_W, N_ITEMS, PROG_X0, PROG_Y),
            'Begin JS Routine': "prog_i = %s.thisN + 1;\nprog_txt = String(prog_i) + '/%d';\nprog_w = %s * prog_i / %d.0;\nprog_pos = [%s + prog_w / 2.0, %s];\nprog_size = [prog_w, 0.014];\n" % (_loop, N_ITEMS, PROG_W, N_ITEMS, PROG_X0, PROG_Y)})
    rect(rt, pre + '_prog_track_' + tag, pos=(PROG_X0 + PROG_W / 2.0, PROG_Y), size=(PROG_W, 0.014), fill='#3a3a3a')
    _pf = rect(rt, pre + '_prog_fill_' + tag, pos='prog_pos', size='prog_size', fill='lightgrey')
    _pf.params['pos'].updates = 'set every repeat'; _pf.params['size'].updates = 'set every repeat'
    _pt = text(rt, pre + '_prog_text_' + tag, '$prog_txt', pos=(PROG_X0 + PROG_W + 0.06, PROG_Y), h=0.026, color='lightgrey')
    _pt.params['text'].updates = 'set every repeat'
    tt = text(rt, pre + '_text_' + tag, '$text', pos=(0, 0.2), h=0.04, wrap=1.3); tt.params['text'].updates = 'set every repeat'
    sl = slider(rt, pre + '_slider_' + tag, '(1, 2, 3, 4, 5, 6, 7)',
           "'1\\nабсолютно\\nне согласен', '2\\nне согласен', '3\\nскорее\\nне согласен', '4\\nне знаю,\\nне уверен', '5\\nскорее\\nсогласен', '6\\nсогласен', '7\\nабсолютно\\nсогласен'",
           pos=(0, -0.12), size=(1.3, 0.06), style='rating', end=False)
    # readOnly=False: ответ мышью работает и офлайн, и онлайн (PsychoJS всё равно игнорирует readOnly)
    sl.params['readOnly'].val = False
    text(rt, pre + '_hint_' + tag, 'Стрелки влево и вправо или клавиши 1\u20137: выбрать ответ.  Пробел: подтвердить', pos=(0, -0.4), h=0.026, color='lightgrey')
    # отдельный Keyboard-компонент: он читает event.code и работает при любой раскладке,
    # в отличие от event.getKeys()/eventManager (там пробел ловится ненадёжно)
    kb = key(rt, pre + '_key_' + tag, keys="'left','right','space','1','2','3','4','5','6','7'")
    kb.params['forceEndRoutine'].val = False
    kb.params['store'].val = 'nothing'
    kb.params['storeCorrect'].val = False
    sname = pre + '_slider_' + tag
    kname = '_' + pre + '_key_' + tag + '_allKeys'
    code(rt, 'code_' + pre + '_' + tag,
         **{'Begin Routine': "resp = None\nkey_i = 0\n",
            'Begin JS Routine': "resp = null;\nkeyI = 0;\n",
            # Ответ мышью шкала записывает сама, когда кнопка мыши отпущена; код только читает его.
            # Ответ клавишами записывается в шкалу (recordRating), поэтому маркер и ответ всегда совпадают,
            # а маркер не возвращается каждый кадр на прежнее место и не мешает щелчку или перетаскиванию.
            'Each Frame': """_r = {s}.getRating()
if _r is not None and int(round(_r)) != resp:
    resp = int(round(_r))
while key_i < len({k}):
    _k = {k}[key_i].name
    key_i += 1
    _new = None
    if _k in ['1', '2', '3', '4', '5', '6', '7']:
        _new = int(_k)
    elif _k == 'left':
        _new = 4 if resp is None else max(1, resp - 1)
    elif _k == 'right':
        _new = 4 if resp is None else min(7, resp + 1)
    elif _k == 'space' and resp is not None:
        continueRoutine = False
    if _new is not None and _new != resp:
        resp = _new
        {s}.recordRating(resp)
""".format(s=sname, k=kname),
            'Each JS Frame': """var _r = {s}.getRating();
if (typeof _r !== 'undefined' && _r !== null && Math.round(_r) !== resp) {{ resp = Math.round(_r); }}
while (keyI < {k}.length) {{
  var _k = {k}[keyI].name;
  keyI += 1;
  var _new = null;
  if (['1','2','3','4','5','6','7'].indexOf(_k) >= 0) {{ _new = parseInt(_k); }}
  else if (_k === 'left') {{ _new = ((resp === null) || (typeof resp === 'undefined')) ? 4 : Math.max(1, resp - 1); }}
  else if (_k === 'right') {{ _new = ((resp === null) || (typeof resp === 'undefined')) ? 4 : Math.min(7, resp + 1); }}
  else if (_k === 'space' && resp !== null && typeof resp !== 'undefined') {{ continueRoutine = false; }}
  if (_new !== null && _new !== resp) {{ resp = _new; {s}.recordRating(resp); }}
}}
""".format(s=sname, k=kname),
            'End Routine': "{st}[int(item_n)] = resp\nthisExp.addData('{p}_' + str(item_n), resp)\nthisExp.addData('{p}_rt_' + str(item_n), t)\nthisExp.addData('{p}_keys_' + str(item_n), key_i)\n".format(st=store, p=pre),
            'End JS Routine': "{st}[Number(item_n)] = resp;\npsychoJS.experiment.addData('{p}_' + String(item_n), resp);\npsychoJS.experiment.addData('{p}_rt_' + String(item_n), t);\npsychoJS.experiment.addData('{p}_keys_' + String(item_n), keyI);\n".format(st=store, p=pre)})
    outer = TrialHandler(exp, name=pre + '_block_' + tag, loopType='sequential', nReps=nrepsVar, isTrials=False); outer.params['nReps'].valType='code'
    exp.flow.addLoop(outer, startPos=len(exp.flow), endPos=len(exp.flow))
    exp.flow.addRoutine(ri, pos=len(exp.flow) - 1)
    inner = TrialHandler(exp, name=pre + '_items_' + tag, loopType='sequential', nReps=1,
                         conditionsFile=cond, isTrials=True)
    exp.flow.addLoop(inner, startPos=len(exp.flow) - 1, endPos=len(exp.flow) - 1)
    exp.flow.addRoutine(rt, pos=len(exp.flow) - 2)

def add_tobacyk_block(tag, nrepsVar):
    add_questionnaire_block(tag, nrepsVar, 'tob', 'tobacyk.xlsx', 'tob_resp')

def add_neutral_block(tag, nrepsVar):
    add_questionnaire_block(tag, nrepsVar, 'neu', 'neutral.xlsx', 'neu_resp')

# перед выбором: группы 1 и 2 заполняют шкалу Тобасика, группы 3 и 4 нейтральный опросник
add_tobacyk_block('before', 'nBefore')
add_neutral_block('before', 'nAfter')


def two_button_routine(name, instr_expr, left_label, right_label, left_val, right_val, resp_var, rt_var, col_resp, col_rt, end_py='', end_js='', begin_py='', begin_js=''):
    """Экран с инструкцией сверху (некрупно) и двумя кнопками под ней; формат одинаков для контрольного вопроса и выбора.
    Ответ мышью либо стрелками. Время от появления экрана (то есть включая чтение инструкции) до ответа пишется в col_rt;
    выбранная кнопка подсвечивается на 0,35 с. instr_expr: строка текста либо '$переменная', заданная в begin_py/begin_js."""
    r = routine(name)
    bl, br = 'btn_' + name + '_l', 'btn_' + name + '_r'
    code(r, 'code_' + name,
     **{'Begin Routine': begin_py + "%s = ''\n%s = -1\nend_at = None\nevent.clearEvents()\n_rm = event.Mouse(win=win)\n_m0 = list(_rm.getPos())\n_move_t = -1\n_method = ''\n_blur0 = blur_count\n" % (resp_var, rt_var),
        'Begin JS Routine': begin_js + "%s = ''; %s = -1; end_at = null;\npsychoJS.eventManager.clearEvents();\n_rm = new core.Mouse({win: psychoJS.window});\n_m0 = _rm.getPos().slice();\n_move_t = -1; _method = ''; _blur0 = blur_count;\n" % (resp_var, rt_var),
        'Each Frame': """if _move_t < 0:
    _mp = _rm.getPos()
    if abs(_mp[0] - _m0[0]) > 0.005 or abs(_mp[1] - _m0[1]) > 0.005:
        _move_t = t
if end_at is None:
    keys = event.getKeys(keyList=['left', 'right'])
    if 'left' in keys or {bl}.numClicks > 0:
        {rv} = '{lv}'; {tv} = t; end_at = t + 0.35
        _method = 'key' if 'left' in keys else 'mouse'
        {bl}.fillColor = 'goldenrod'
    elif 'right' in keys or {br}.numClicks > 0:
        {rv} = '{rvl}'; {tv} = t; end_at = t + 0.35
        _method = 'key' if 'right' in keys else 'mouse'
        {br}.fillColor = 'goldenrod'
elif t >= end_at:
    continueRoutine = False
""".format(bl=bl, br=br, rv=resp_var, tv=rt_var, lv=left_val, rvl=right_val),
        'Each JS Frame': """if (_move_t < 0) {{
  var _mp = _rm.getPos();
  if (Math.abs(_mp[0] - _m0[0]) > 0.005 || Math.abs(_mp[1] - _m0[1]) > 0.005) {{ _move_t = t; }}
}}
if (end_at === null) {{
  var keys = psychoJS.eventManager.getKeys({{keyList: ['left', 'right']}});
  if (keys.indexOf('left') >= 0 || {bl}.numClicks > 0) {{
    {rv} = '{lv}'; {tv} = t; end_at = t + 0.35;
    _method = (keys.indexOf('left') >= 0) ? 'key' : 'mouse';
    {bl}.setFillColor(new util.Color('goldenrod'));
  }} else if (keys.indexOf('right') >= 0 || {br}.numClicks > 0) {{
    {rv} = '{rvl}'; {tv} = t; end_at = t + 0.35;
    _method = (keys.indexOf('right') >= 0) ? 'key' : 'mouse';
    {br}.setFillColor(new util.Color('goldenrod'));
  }}
}} else if (t >= end_at) {{
  continueRoutine = false;
}}
""".format(bl=bl, br=br, rv=resp_var, tv=rt_var, lv=left_val, rvl=right_val),
        'End Routine': end_py + "thisExp.addData('%s', %s)\nthisExp.addData('%s', %s)\nthisExp.addData('%s_method', _method)\nthisExp.addData('%s_first_move', _move_t)\nthisExp.addData('%s_blur', blur_count - _blur0)\n" % (col_resp, resp_var, col_rt, rt_var, name, name, name),
        'End JS Routine': end_js + "psychoJS.experiment.addData('%s', %s);\npsychoJS.experiment.addData('%s', %s);\npsychoJS.experiment.addData('%s_method', _method);\npsychoJS.experiment.addData('%s_first_move', _move_t);\npsychoJS.experiment.addData('%s_blur', blur_count - _blur0);\n" % (col_resp, resp_var, col_rt, rt_var, name, name, name)})
    ti = text(r, name + '_instr', instr_expr, pos=(0, 0.22), h=0.027, wrap=1.5)
    if instr_expr.startswith('$'):
        ti.params['text'].updates = 'set every repeat'
    button(r, bl, left_label, pos=(-0.25, -0.12), size=(0.36, 0.14), end=False)
    button(r, br, right_label, pos=(0.25, -0.12), size=(0.36, 0.14), end=False)
    text(r, name + '_keys', '← клавиша влево                                клавиша вправо →', pos=(0, -0.26), h=0.026, color='lightgrey')
    return r

# --- 3б. контрольный вопрос: инструкция и две кнопки на одном экране, формат тот же, что у выбора (RT0) ---
r = two_button_routine('control_q', TXT_CONTROL, 'Потолок', 'Нет потолка', 'ceiling', 'no_ceiling',
                       'control_resp', 'control_rt', 'control_resp', 'control_rt')
exp.flow.addRoutine(r, pos=len(exp.flow))

# --- 4б. экран выбора: только кнопки, мышь либо стрелки (RT1) ---
r = two_button_routine('choice', '$instr_txt', 'Магия', 'Пропустить', 'magic', 'skip',
                       'choice_resp', 'choice_rt', 'choice', 'choice_rt',
                       end_py="nEffort = 1 if (choice_resp == 'magic' and cost == 'hard') else 0\n",
                       end_js="nEffort = (choice_resp === 'magic' && cost === 'hard') ? 1 : 0;\n",
                       begin_py="instr_txt = TXT_CHOICE_HARD if cost == 'hard' else TXT_CHOICE_EASY\n",
                       begin_js="instr_txt = (cost === 'hard') ? TXT_CHOICE_HARD : TXT_CHOICE_EASY;\nhist_update('c');\n")
# тексты инструкций доступны в коде обоих вариантов
_c = [C for C in r if C.getType() == 'CodeComponent'][0]
_c.params['Begin Experiment'].val = "TXT_CHOICE_EASY = %r\nTXT_CHOICE_HARD = %r\n" % (TXT_CHOICE_EASY, TXT_CHOICE_HARD)
_c.params['Begin JS Experiment'].val = "TXT_CHOICE_EASY = %s;\nTXT_CHOICE_HARD = %s;\n" % (json.dumps(TXT_CHOICE_EASY, ensure_ascii=False), json.dumps(TXT_CHOICE_HARD, ensure_ascii=False))
exp.flow.addRoutine(r, pos=len(exp.flow))

# --- 5. effort (цикл nReps = nEffort, только нажавшие «Магия» в группах 2 и 4) ---
# Ввод не ограничивается ни ошибками, ни числом знаков: «Готово» всегда ведёт дальше. В данные пишется аналитика:
# сколько букв напечатано, сколько раз (в проходах алфавита) и насколько правильно.
PY_ALPHA_CHECK = """RU_ALPHA = 'абвгдежзийклмнопрстуфхцчшщъыьэюя'
def _lev(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (0 if ca == cb else 1)))
        prev = cur
    return prev[-1]
def check_alpha(s, want_upper):
    # возвращает: статус (empty/typed), число букв, проходы (букв / 32), целое число проходов,
    # процент правильности, расстояние до эталона, доля прописных
    letters = ''.join(ch for ch in (s or '') if ch.isalpha())
    if not letters:
        return ('empty', 0, 0.0, 0, 0.0, -1, 0.0)
    upper = 100.0 * sum(1 for ch in letters if ch.isupper()) / len(letters)
    low = letters.lower().replace('ё', '')
    n = len(low)
    passes = n / float(len(RU_ALPHA))
    k = max(1, int(passes + 0.5))  # округление как Math.round в JS
    k_cmp = min(k, 20)
    target = RU_ALPHA * k_cmp
    d = _lev(low[:len(target) + 32], target)
    acc = max(0.0, 100.0 * (1.0 - d / float(len(target))))
    return ('typed', len(letters), passes, k, acc, d, upper)
"""
JS_ALPHA_CHECK = """RU_ALPHA = 'абвгдежзийклмнопрстуфхцчшщъыьэюя';
_lev = function(a, b) {
  var prev = []; for (var j = 0; j <= b.length; j++) { prev.push(j); }
  for (var i = 1; i <= a.length; i++) {
    var cur = [i];
    for (var j2 = 1; j2 <= b.length; j2++) {
      cur.push(Math.min(prev[j2] + 1, cur[j2 - 1] + 1, prev[j2 - 1] + ((a[i - 1] === b[j2 - 1]) ? 0 : 1)));
    }
    prev = cur;
  }
  return prev[b.length];
};
check_alpha = function(s, want_upper) {
  var letters = (s || '').replace(/[^A-Za-zА-Яа-яЁё]/g, '');
  if (letters.length === 0) { return ['empty', 0, 0.0, 0, 0.0, -1, 0.0]; }
  var nUp = 0; for (var q = 0; q < letters.length; q++) { var ch = letters[q]; if (ch !== ch.toLowerCase()) { nUp += 1; } }
  var upper = 100.0 * nUp / letters.length;
  var low = letters.toLowerCase().replace(/ё/g, '');
  var n = low.length;
  var passes = n / RU_ALPHA.length;
  var k = Math.max(1, Math.round(passes));
  var kCmp = Math.min(k, 20);
  var target = ''; for (var r = 0; r < kCmp; r++) { target += RU_ALPHA; }
  var d = _lev(low.slice(0, target.length + 32), target);
  var acc = Math.max(0.0, 100.0 * (1.0 - d / target.length));
  return ['typed', letters.length, passes, k, acc, d, upper];
};
"""
MSG = {'empty': 'Поле пустое. Введите алфавит и нажмите «Готово».',
       'wrong': 'Похоже, в алфавите есть пропуски или ошибки. Проверьте, пожалуйста, и нажмите «Готово» ещё раз.',
       'case_upper': 'Пожалуйста, введите алфавит ПРОПИСНЫМИ (заглавными) буквами.',
       'case_lower': 'Пожалуйста, введите алфавит строчными (маленькими) буквами.'}

def alpha_routine(name, box, btn, fb, prefix, want_upper, txt):
    """Экран с вводом алфавита: нажатие «Готово» всегда завершает экран, ввод не блокирует прохождение.
    Код считает аналитику ввода (число букв, проходов, процент правильности) и пишет её в данные; ввод ничем не ограничен."""
    r = routine(name)
    text(r, name + '_text', txt, pos=(0, 0.3), h=0.03, wrap=1.3)
    textbox(r, box, pos=(0, -0.02), size=(1.2, 0.3), placeholder='нажмите сюда и печатайте', h=0.03)
    button(r, btn, 'Готово', pos=(0, -0.36), end=False)
    fbc = text(r, fb, '', pos=(0, -0.24), h=0.028, wrap=1.3, color='gold')
    # время первого нажатия клавиши в поле: начало печати
    start_py = ("_cur = %s.text or ''\nif _cur != %s_prev:\n    if len(_cur) < len(%s_prev):\n        %s_del += 1\n    %s_prev = _cur\n    %s_last = t\n    if %s_start < 0:\n        %s_start = t\n" % (box, prefix, prefix, prefix, prefix, prefix, prefix, prefix))
    start_js = ("var _cur = %s.text || '';\nif (_cur !== %s_prev) { if (_cur.length < %s_prev.length) { %s_del += 1; } %s_prev = _cur; %s_last = t; if (%s_start < 0) { %s_start = t; } }\n" % (box, prefix, prefix, prefix, prefix, prefix, prefix, prefix))
    case_msg = MSG['case_upper'] if want_upper else MSG['case_lower']
    wu_py = 'True' if want_upper else 'False'
    wu_js = 'true' if want_upper else 'false'
    code(r, 'code_' + name,
     **{'Begin Experiment': PY_ALPHA_CHECK,
        'Begin JS Experiment': JS_ALPHA_CHECK,
        'Begin Routine': "%s_clicks = 0\n%s_attempts = 0\n%s_res = ('empty', 0, 0.0, 0, 0.0, -1, 0.0)\n%s_start = -1\n%s_last = -1\n%s_prev = ''\n%s_attempt_times = []\n%s_del = 0\n" % ((prefix,) * 8),
        'Begin JS Routine': "%s_clicks = 0; %s_attempts = 0; %s_res = ['empty', 0, 0.0, 0, 0.0, -1, 0.0]; %s_start = -1; %s_last = -1; %s_prev = ''; %s_attempt_times = []; %s_del = 0;\n" % ((prefix,) * 8),
        'Each Frame': start_py + """if {btn}.numClicks > {p}_clicks:
    {p}_clicks = {btn}.numClicks
    {p}_attempts += 1
    {p}_attempt_times.append(round(t, 3))
    {p}_res = check_alpha({box}.text, {wu})
    continueRoutine = False
""".format(btn=btn, p=prefix, box=box, wu=wu_py, fb=fb, m_empty=MSG['empty'], m_wrong=MSG['wrong'], m_case=case_msg),
        'Each JS Frame': start_js + """if ({btn}.numClicks > {p}_clicks) {{
  {p}_clicks = {btn}.numClicks;
  {p}_attempts += 1;
  {p}_attempt_times.push(Math.round(t * 1000) / 1000);
  {p}_res = check_alpha({box}.text, {wu});
  continueRoutine = false;
}}
""".format(btn=btn, p=prefix, box=box, wu=wu_js, fb=fb, m_empty=json.dumps(MSG['empty'], ensure_ascii=False), m_wrong=json.dumps(MSG['wrong'], ensure_ascii=False), m_case=json.dumps(case_msg, ensure_ascii=False)),
        'End Routine': """txt = {box}.text or ''
thisExp.addData('{p}_text', txt)
thisExp.addData('{p}_len', len(txt))
thisExp.addData('{p}_status', {p}_res[0])
thisExp.addData('{p}_letters', {p}_res[1])
thisExp.addData('{p}_passes', round({p}_res[2], 2))
thisExp.addData('{p}_times', {p}_res[3])
thisExp.addData('{p}_acc_pct', round({p}_res[4], 1))
thisExp.addData('{p}_dist', {p}_res[5])
thisExp.addData('{p}_upper_pct', round({p}_res[6], 1))
thisExp.addData('{p}_attempts', {p}_attempts)
thisExp.addData('{p}_start', {p}_start)
thisExp.addData('{p}_last_key', {p}_last)
thisExp.addData('{p}_typing', ({p}_last - {p}_start) if {p}_start >= 0 else -1)
thisExp.addData('{p}_attempt_times', ';'.join(str(x) for x in {p}_attempt_times))
thisExp.addData('{p}_deletions', {p}_del)
thisExp.addData('{p}_time', t)
""".format(box=box, p=prefix),
        'End JS Routine': """var txt = {box}.text || '';
psychoJS.experiment.addData('{p}_text', txt);
psychoJS.experiment.addData('{p}_len', txt.length);
psychoJS.experiment.addData('{p}_status', {p}_res[0]);
psychoJS.experiment.addData('{p}_letters', {p}_res[1]);
psychoJS.experiment.addData('{p}_passes', Math.round({p}_res[2] * 100) / 100);
psychoJS.experiment.addData('{p}_times', {p}_res[3]);
psychoJS.experiment.addData('{p}_acc_pct', Math.round({p}_res[4] * 10) / 10);
psychoJS.experiment.addData('{p}_dist', {p}_res[5]);
psychoJS.experiment.addData('{p}_upper_pct', Math.round({p}_res[6] * 10) / 10);
psychoJS.experiment.addData('{p}_attempts', {p}_attempts);
psychoJS.experiment.addData('{p}_start', {p}_start);
psychoJS.experiment.addData('{p}_last_key', {p}_last);
psychoJS.experiment.addData('{p}_typing', ({p}_start >= 0) ? ({p}_last - {p}_start) : -1);
psychoJS.experiment.addData('{p}_attempt_times', {p}_attempt_times.join(';'));
psychoJS.experiment.addData('{p}_deletions', {p}_del);
psychoJS.experiment.addData('{p}_time', t);
""".format(box=box, p=prefix)})
    return r

r = alpha_routine('effort', 'effort_box', 'effort_done', 'effort_fb', 'effort', True, TXT_EFFORT)
lp = TrialHandler(exp, name='effort_loop', loopType='sequential', nReps='nEffort', isTrials=False); lp.params['nReps'].valType='code'
exp.flow.addLoop(lp, startPos=len(exp.flow), endPos=len(exp.flow))
exp.flow.addRoutine(r, pos=len(exp.flow) - 1)

# --- 7. после выбора: группы 3 и 4 заполняют шкалу Тобасика, группы 1 и 2 нейтральный опросник ---
add_tobacyk_block('after', 'nAfter')
add_neutral_block('after', 'nBefore')

# --- 8. suspicion ---
r = routine('suspicion')
text(r, 'susp_text', TXT_SUSP, pos=(0, 0.3), h=0.03, wrap=1.3)
textbox(r, 'susp_box', pos=(0, -0.02), size=(1.2, 0.26), placeholder='нажмите сюда и печатайте', h=0.03)
button(r, 'susp_done', 'Готово', pos=(0, -0.36))
code(r, 'code_susp', **{'End Routine': "thisExp.addData('susp_time', t)\nthisExp.addData('susp_len', len(susp_box.text or ''))\n", 'End JS Routine': "psychoJS.experiment.addData('susp_time', t);\npsychoJS.experiment.addData('susp_len', (susp_box.text || '').length);\n"})
exp.flow.addRoutine(r, pos=len(exp.flow))

# --- 8а. номер строки для студентов РАНХиГС (предпоследний экран) ---
r = routine('row_entry')
text(r, 'row_text', TXT_ROW, pos=(0, 0.25), h=0.03, wrap=1.3)
textbox(r, 'row_box', pos=(0, 0.0), size=(0.5, 0.08), placeholder='номер строки', h=0.035)
button(r, 'row_done', 'Готово', pos=(0, -0.2))
code(r, 'code_row',
 **{'End Routine': "thisExp.addData('row_number', (row_box.text or '').strip())\nthisExp.addData('row_time', t)\n",
    'End JS Routine': "psychoJS.experiment.addData('row_number', (row_box.text || '').trim());\npsychoJS.experiment.addData('row_time', t);\n"})
exp.flow.addRoutine(r, pos=len(exp.flow))

# --- 9. thanks + отправка данных через DataPipe ---
r = routine('thanks')
code(r, 'code_score', **{'Begin Routine': "thisExp.addData('total_time', globalClock.getTime())\nthisExp.addData('blur_count', blur_count)\nthisExp.addData('neu_n_answered', sum(1 for v in neu_resp.values() if v is not None))\nSUB = {'TRB': [1, 8, 15, 22], 'Psi': [2, 9, 16, 23], 'Witch': [3, 10, 17, 24], 'Super': [4, 11, 18],\n       'Spirit': [5, 12, 19, 25], 'ELF': [6, 13, 20], 'Precog': [7, 14, 21, 26]}\ndef _v(i):\n    x = tob_resp.get(i)\n    if x is None: return None\n    x = float(x)\n    return 8 - x if i == 23 else x\nvals = [_v(i) for i in range(1, 27)]\nif all(v is not None for v in vals):\n    for k, idx in SUB.items():\n        thisExp.addData('RPBS_' + k, sum(_v(i) for i in idx))\n    thisExp.addData('RPBS_total', sum(vals))\n    thisExp.addData('RPBS_mean', sum(vals) / 26.0)\n", 'Begin JS Routine': "psychoJS.experiment.addData('total_time', globalClock.getTime());\npsychoJS.experiment.addData('blur_count', blur_count);\nvar _nn = 0; for (var _k in neu_resp) { if (neu_resp[_k] !== null && neu_resp[_k] !== undefined) _nn += 1; } psychoJS.experiment.addData('neu_n_answered', _nn);\nvar SUB = {'TRB': [1, 8, 15, 22], 'Psi': [2, 9, 16, 23], 'Witch': [3, 10, 17, 24], 'Super': [4, 11, 18],\n       'Spirit': [5, 12, 19, 25], 'ELF': [6, 13, 20], 'Precog': [7, 14, 21, 26]};\nfunction _v(i) { var x = tob_resp[i]; if (x === undefined || x === null) return null; x = Number(x); return (i === 23) ? 8 - x : x; }\nvar vals = []; var ok = true;\nfor (var i = 1; i <= 26; i++) { var v = _v(i); if (v === null) ok = false; vals.push(v); }\nif (ok) {\n  for (var k in SUB) { var ssum = 0; for (var j = 0; j < SUB[k].length; j++) { ssum += _v(SUB[k][j]); } psychoJS.experiment.addData('RPBS_' + k, ssum); }\n  var tot = vals.reduce(function(a, b) { return a + b; }, 0);\n  psychoJS.experiment.addData('RPBS_total', tot);\n  psychoJS.experiment.addData('RPBS_mean', tot / 26.0);\n}\n"})
text(r, 'thanks_text', TXT_THANKS_LOCAL, pos=(0, 0.22))
# код участника крупно и пояснение к нему: онлайн появляются после ответа сервера о сохранении
text(r, 'thanks_code', '', pos=(0, -0.03), h=0.085, color='gold')
text(r, 'thanks_note', '', pos=(0, -0.27), h=0.027, wrap=1.4)
# Онлайн данные отправляются в начале этого экрана, а не после нажатия пробела: участник видит, что ответы сохранены,
# и только после этого может завершить. При сбое сети отправка повторяется, клавиша R запускает её ещё раз.
code(r, 'code_datapipe', **{
 'Begin JS Experiment': "TXT_THANKS_BASE = %s;\nTXT_SAVING = %s;\nTXT_SAVED = %s;\nTXT_SAVE_FAILED = %s;\nTXT_SAVE_OFF = %s;\nTXT_CODE_NOTE = %s;\nTXT_SAVE_REFUSED = %s;\n" % tuple(
     json.dumps(x, ensure_ascii=False) for x in (TXT_THANKS_BASE, TXT_SAVING, TXT_SAVED, TXT_SAVE_FAILED, TXT_SAVE_OFF, TXT_CODE_NOTE, TXT_SAVE_REFUSED)),
 'Begin Experiment': "TXT_CODE_NOTE = %r\n" % TXT_CODE_NOTE,
 'Begin Routine': "event.clearEvents()\nthanks_code.text = raffle_code[:3] + ' ' + raffle_code[3:]\nthanks_note.text = TXT_CODE_NOTE\n",
 'Begin JS Routine': """psychoJS.eventManager.clearEvents();
hist_update('d');
dp_shown = '';
psychoJS.experiment.addData('utc_end_ms', Date.now());
psychoJS.experiment.addData('view_scale_min', Math.round(view_scale_min * 1000) / 1000);
psychoJS.experiment.addData('win_w_end', window.innerWidth); psychoJS.experiment.addData('win_h_end', window.innerHeight);
dp_send('');
""",
 'Each Frame': """if event.getKeys(keyList=['space']):
    continueRoutine = False
""",
 'Each JS Frame': """if (dp_state !== dp_shown) {
  dp_shown = dp_state;
  if (dp_state === 'ok') {
    thanks_text.setText(TXT_THANKS_BASE + TXT_SAVED);
    thanks_code.setText(raffle_code.slice(0, 3) + ' ' + raffle_code.slice(3));
    thanks_note.setText(TXT_CODE_NOTE);
  } else {
    thanks_code.setText(''); thanks_note.setText('');
    // сбой сети и отказ сервера различаются: при отказе участник видит код ошибки и просьбу написать исследователю
    var _fail = (dp_error && dp_error !== 'network') ? TXT_SAVE_REFUSED.replace('{err}', String(dp_error)) : TXT_SAVE_FAILED;
    thanks_text.setText(TXT_THANKS_BASE + ((dp_state === 'failed') ? _fail : ((dp_state === 'off') ? TXT_SAVE_OFF : TXT_SAVING)));
  }
}
var _tk = psychoJS.eventManager.getKeys({keyList: ['space', 'r']});
if (dp_state === 'failed' && _tk.indexOf('r') >= 0) { dp_send(''); }
else if (dp_state !== 'sending' && _tk.indexOf('space') >= 0) { continueRoutine = false; }
""",
 # после кнопки OK в завершающем окне открывается та же ссылка с пометкой ?done=1: проверка перед запуском показывает
 # на ней код участника (его можно скопировать) и ссылку на канал, а неотправленные ответы отправляет ещё раз
 'End JS Routine': """if (!nDebug && dp_state !== 'off') { try { psychoJS.setRedirectUrls(window.location.origin + window.location.pathname + '?done=1' + ((dp_state === 'ok') ? '&c=' + raffle_code : ''), undefined); } catch (e) {} }
""",
 'End JS Experiment': """// Отправка уже выполнена на последнем экране. Если эксперимент закрыт раньше (отладочный выход по Esc),
// отправляется то, что успело накопиться, с пометкой partial в имени файла.
if (typeof dp_send === 'function' && dp_state === 'idle' && psychoJS.experiment._trialsData.length > 0) { dp_send('partial'); }
psychoJS._saveResults = 0;
"""})
exp.flow.addRoutine(r, pos=len(exp.flow))

exp.saveToXML(os.path.join(OUT, 'magic_vkr.psyexp'))
print('saved', os.listdir(OUT))
