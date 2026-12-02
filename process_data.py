# -*- coding: utf-8 -*-
"""Сворачивает csv-файлы PsychoPy (строка на каждый пункт опросника) в таблицу
одна строка на участника. Запуск: python3 process_data.py data  ->  data/participants.csv
Работает и с файлами из DataPipe (разделитель ;): один сеанс, пришедший дважды, учитывается один раз,
повторные прохождения одного человека помечаются (repeat_prior, repeat_dup).
Версия от 22 ноября 2026 года: имени в данных нет, человек определяется браузером, полом и возрастом (за одним
компьютером исследование могут пройти разные люди); ответы прохождений из одного браузера сравниваются, и почти
полное совпадение считается повтором того же человека (excl_same_answers); добавлены отметки по критериям
исключения из заявки (одинаковые ответы на шкалу, время вне 3–60 с, уход со вкладки), итоговая отметка analysis_ok
учитывает все критерии.
Версия от 1 декабря 2026 года: розыгрыша нет, кода участника в данных нет.
Версия от 2 декабря 2026 года: студенты указывают номер строки и группу (row_number, row_group); группа приводится
к одному написанию (row_group_norm), список для начисления баллов пишется в students_points.csv."""
import sys, os, glob, csv, re
import pandas as pd

folder = sys.argv[1] if len(sys.argv) > 1 else 'data'
RT_MIN, RT_MAX = 3.0, 60.0   # границы времени на экранах контрольного вопроса и выбора, секунды (заявка v5_13)
SAME_SHARE_MAX = 0.9         # доля совпавших ответов на 52 утверждения, начиная с которой прохождение из того же браузера считается повтором
KEEP = ['session_id', 'cond_index', 'name_hash', 'prev_starts', 'prev_choice_seen', 'prev_completed', 'browser_prev_starts', 'browser_prev_choice', 'browser_prev_completed', 'src', 'cond_wait',
        'name', 'sex', 'age', 'age_ok', 'age_block_prev', 'row_number', 'row_group', 'group', 'group_source', 'order', 'cost',
        'browser_id', 'user_agent', 'screen_w', 'screen_h', 'win_w', 'win_h', 'win_w_end', 'win_h_end', 'view_scale_min', 'lang', 'tz_offset_min', 'touch', 'blur_count', 'total_time', 'utc_start_ms', 'utc_end_ms',
        'welcome_time', 'consent_time', 'tob_instr_time', 'neu_instr_time', 'neu_n_answered', 'control_q_method', 'control_q_first_move', 'choice_method', 'choice_first_move', 'effort_deletions',
        'control_q_blur', 'choice_blur', 'susp_len', 'susp_time', 'row_time',
        'control_resp', 'control_rt', 'choice', 'choice_rt',
        'effort_status', 'effort_letters', 'effort_times', 'effort_acc_pct', 'effort_upper_pct', 'effort_dist', 'effort_attempts', 'effort_len', 'effort_start', 'effort_last_key', 'effort_typing', 'effort_attempt_times', 'effort_passes', 'effort_time', 'effort_text',
        'susp_box.text', 'debug', 'RPBS_TRB', 'RPBS_Psi', 'RPBS_Witch', 'RPBS_Super', 'RPBS_Spirit',
        'RPBS_ELF', 'RPBS_Precog', 'RPBS_total', 'RPBS_mean', 'date', 'expName', 'psychopyVersion', 'frameRate']
SUB = {'TRB': [1, 8, 15, 22], 'Psi': [2, 9, 16, 23], 'Witch': [3, 10, 17, 24], 'Super': [4, 11, 18],
       'Spirit': [5, 12, 19, 25], 'ELF': [6, 13, 20], 'Precog': [7, 14, 21, 26]}

rows = []
for f in sorted(glob.glob(os.path.join(folder, '*.csv'))):
    if os.path.basename(f) in ('participants.csv', 'participants_open.csv', 'students_points.csv'):
        continue
    with open(f, encoding='utf-8-sig') as fh:
        head = fh.readline()
    sep = ';' if head.count(';') > head.count(',') else ','
    df = pd.read_csv(f, sep=sep, dtype={'row_number': str, 'row_group': str})
    rec = {'file': os.path.basename(f)}
    for c in KEEP:
        if c in df.columns:
            v = df[c].dropna()
            rec[c] = v.iloc[0] if len(v) else None
    for i in range(1, 27):
        for pref in ('tob_', 'tob_rt_', 'tob_keys_', 'neu_', 'neu_rt_', 'neu_keys_'):
            c = f'{pref}{i}'
            if c in df.columns:
                v = df[c].dropna()
                rec[c] = float(v.iloc[0]) if len(v) else None
    # время заполнения опросников (сумма времени по пунктам) для проверки, что нейтральный опросник сопоставим по длительности
    for pref in ('tob', 'neu'):
        rts = [rec.get(f'{pref}_rt_{i}') for i in range(1, 27)]
        rec[f'{pref}_dur'] = sum(rts) if all(r is not None for r in rts) else None
    neu = [rec.get(f'neu_{i}') for i in range(1, 27)]
    rec['neu_mean'] = sum(neu) / 26.0 if all(v is not None for v in neu) else None
    # пересчёт шкал на случай, если код в эксперименте не сработал
    vals = {i: rec.get(f'tob_{i}') for i in range(1, 27)}
    if all(v is not None for v in vals.values()):
        vals[23] = 8 - vals[23]
        for k, idx in SUB.items():
            rec[f'RPBS_{k}'] = sum(vals[i] for i in idx)
        rec['RPBS_total'] = sum(vals.values())
        rec['RPBS_mean'] = rec['RPBS_total'] / 26.0
    rec['complete'] = int(rec.get('choice') is not None and rec.get('RPBS_total') is not None and rec.get('neu_mean') is not None)
    # ввод алфавита не ограничивался; правило зачёта выбора «Магия» в платных группах задаётся при анализе
    # по effort_times (сколько раз напечатан алфавит) и effort_acc_pct (процент правильности)
    rows.append(rec)

out = pd.DataFrame(rows)
if len(out) == 0:
    print('нет файлов данных в', folder); sys.exit(0)
for c in ('prev_choice_seen', 'prev_completed', 'debug'):
    out[c] = pd.to_numeric(out[c], errors='coerce').fillna(0) if c in out.columns else 0
if 'browser_id' not in out.columns:
    out['browser_id'] = out['file']
# 1. один и тот же сеанс мог прийти дважды (повторная отправка, частичный файл): остаётся самый полный файл
if 'session_id' in out.columns:
    out['_n'] = out.notna().sum(axis=1)
    out = out.sort_values(['complete', '_n'], ascending=False)
    has = out['session_id'].notna()
    n0 = int(has.sum())
    out = pd.concat([out[has].drop_duplicates('session_id', keep='first'), out[~has]]).drop(columns='_n')
    print('файлов-дублей одного сеанса убрано:', n0 - int(out['session_id'].notna().sum()))
# 2. отладочные прогоны
if 'debug' in out.columns:
    n_dbg = int((out['debug'] == 1).sum())
    out = out[out['debug'] != 1]
    print('исключено отладочных прогонов:', n_dbg)
# 3. повторные прохождения. Человек определяется браузером, полом и возрастом из стартового окна: другой пол или
#    другой возраст в том же браузере считаются другим человеком (в файлах до 22 ноября 2026 года человек
#    определялся браузером и хешем имени).
#    repeat_prior = 1: этот человек в этом браузере уже доходил до экрана выбора или до конца раньше,
#    то есть видел манипуляцию; такие прохождения исключаются из основного анализа.
#    repeat_dup = 1: в данных несколько завершённых прохождений одного человека; помечены все, кроме самого раннего.
# Порядок прохождений: по всемирному времени начала (utc_start_ms, пишется с 27 ноября 2026 года). В более ранних файлах
# его нет, и момент начала восстанавливается из местного времени участника (date) и смещения его часового пояса (tz_offset_min).
_t = pd.to_numeric(out['utc_start_ms'], errors='coerce') if 'utc_start_ms' in out.columns else pd.Series(float('nan'), index=out.index)
if 'date' in out.columns:
    _loc = pd.to_datetime(out['date'].astype(str), format='%Y-%m-%d_%Hh%M.%S.%f', errors='coerce')
    _off = pd.to_numeric(out['tz_offset_min'], errors='coerce').fillna(0) if 'tz_offset_min' in out.columns else 0
    _t = _t.fillna((_loc - pd.Timestamp('1970-01-01')).dt.total_seconds() * 1000 + _off * 60000)
out['start_utc_ms'] = _t
out = out.sort_values('start_utc_ms', kind='stable')
_age_key = pd.to_numeric(out['age'].astype(str).str.extract(r'(\d+)')[0], errors='coerce') if 'age' in out.columns else pd.Series(float('nan'), index=out.index)
_sex_key = out['sex'].fillna('').astype(str) if 'sex' in out.columns else ''
person = out['browser_id'].astype(str) + '|' + _sex_key + '|' + _age_key.map(lambda v: '' if pd.isna(v) else str(int(v)))
if 'name_hash' in out.columns:
    person = person + '|' + out['name_hash'].fillna('').astype(str)
out['person_key'] = person
out['repeat_prior'] = ((out['prev_choice_seen'] > 0) | (out['prev_completed'] > 0)).astype(int)
done = out['complete'] == 1
out['repeat_dup'] = 0
out.loc[done, 'repeat_dup'] = out[done].duplicated('person_key', keep='first').astype(int)
out['attempt_n'] = out.groupby('person_key').cumcount() + 1
print('прохождений после уже увиденного выбора (repeat_prior):', int(out['repeat_prior'].sum()))
print('повторных завершённых прохождений одного человека (repeat_dup):', int(out['repeat_dup'].sum()))
# 4. возраст: в диалоге он не проверяется, поэтому число извлекается из записи («27 лет» -> 27);
#    age_flag = 1, если числа нет или оно вне 18–99 (критерий выборки «от 18 лет»)
if 'age' in out.columns:
    out['age_num'] = pd.to_numeric(out['age'].astype(str).str.extract(r'(\d+)')[0], errors='coerce')
    out['age_flag'] = (out['age_num'].isna() | (out['age_num'] < 18) | (out['age_num'] > 99)).astype(int)
else:
    out['age_num'] = None; out['age_flag'] = 1
print('возраст отсутствует или вне 18–99 (age_flag):', int(out['age_flag'].sum()))
# 4а. несколько завершённых прохождений из одного браузера. browser_pass_n: номер прохождения в этом браузере
#     по порядку. same_share: наибольшая доля совпавших ответов на 52 утверждения двух опросников с более ранними
#     прохождениями из того же браузера. При same_share не меньше SAME_SHARE_MAX прохождение считается повтором
#     того же человека под другим полом или возрастом (excl_same_answers = 1).
ans_cols = [f'tob_{i}' for i in range(1, 27)] + [f'neu_{i}' for i in range(1, 27)]
out['browser_pass_n'] = 0
out['same_share'] = float('nan')
if all(c in out.columns for c in ans_cols):
    for _bid, _g in out[out['complete'] == 1].groupby('browser_id', sort=False):
        _idx = list(_g.index)
        for _n, _i in enumerate(_idx):
            out.at[_i, 'browser_pass_n'] = _n + 1
            if _n > 0:
                _a = out.loc[_i, ans_cols].astype(float).values
                out.at[_i, 'same_share'] = max(float((_a == out.loc[_j, ans_cols].astype(float).values).mean()) for _j in _idx[:_n])
out['excl_same_answers'] = (out['same_share'] >= SAME_SHARE_MAX).astype(int)
print('завершённых прохождений из браузера, где исследование уже проходили (browser_pass_n > 1):', int((out['browser_pass_n'] > 1).sum()),
      '; из них с почти полным совпадением ответов (excl_same_answers):', int(out['excl_same_answers'].sum()))
# 5. критерии исключения из заявки, в том порядке, в каком они применяются:
#    (1) незавершённые, (2) повторные, (3) одинаковые ответы на все 26 утверждений шкалы веры в паранормальное,
#    включая обратное, (4) время на экране контрольного вопроса или выбора вне RT_MIN–RT_MAX,
#    (5) уход со вкладки на одном из этих двух экранов
def num(c):
    return pd.to_numeric(out[c], errors='coerce') if c in out.columns else pd.Series(float('nan'), index=out.index)
tob_cols = [f'tob_{i}' for i in range(1, 27)]
if all(c in out.columns for c in tob_cols):
    out['excl_straight'] = (out[tob_cols].notna().all(axis=1) & (out[tob_cols].nunique(axis=1) == 1)).astype(int)
else:
    out['excl_straight'] = 0
rt0, rt1 = num('control_rt'), num('choice_rt')
out['excl_rt_fast'] = ((rt0 < RT_MIN) | (rt1 < RT_MIN)).astype(int)
out['excl_rt_slow'] = ((rt0 > RT_MAX) | (rt1 > RT_MAX)).astype(int)
out['excl_blur'] = ((num('control_q_blur') > 0) | (num('choice_blur') > 0)).astype(int)
left = pd.Series(True, index=out.index)
print('движение участников по критериям исключения (каждый критерий применяется к оставшимся):')
for label, bad in (('1. незавершённые', out['complete'] != 1),
                   ('2. повторные (repeat_prior, repeat_dup, excl_same_answers)', (out['repeat_prior'] == 1) | (out['repeat_dup'] == 1) | (out['excl_same_answers'] == 1)),
                   ('   возраст отсутствует или вне 18–99', out['age_flag'] == 1),
                   ('3. одинаковые ответы на шкалу (excl_straight)', out['excl_straight'] == 1),
                   ('4. время вне %g–%g с (excl_rt_fast, excl_rt_slow)' % (RT_MIN, RT_MAX), (out['excl_rt_fast'] == 1) | (out['excl_rt_slow'] == 1)),
                   ('5. уход со вкладки (excl_blur)', out['excl_blur'] == 1)):
    print('  %-52s %d' % (label, int((left & bad).sum())))
    left = left & ~bad
out['analysis_ok'] = left.astype(int)
if 'age_block_prev' in out.columns:
    print('возраст сначала указан меньше 18, затем исправлен (age_block_prev, решение за исследователем):', int((pd.to_numeric(out['age_block_prev'], errors='coerce') == 1).sum()))
# 6. студенты, участвующие за баллы: номер строки и группа с предпоследнего экрана. Группу вводят по-разному
#    (МОПЛ-125, МОПЛ125, мопл_125), поэтому она приводится к одному написанию: прописные буквы, без пробелов,
#    дефисов и подчёркиваний; латинские буквы, которые выглядят как русские, заменяются русскими.
#    row_num: номер строки числом (первое число из введённого).
_LOOKALIKE = str.maketrans('ABCEHKMOPTXY', 'АВСЕНКМОРТХУ')
def group_norm(v):
    if v is None or (isinstance(v, float) and pd.isna(v)): return ''
    return re.sub(r'[\s\-_\u2010-\u2015]+', '', str(v).upper().translate(_LOOKALIKE))
for c in ('row_number', 'row_group'):
    if c not in out.columns: out[c] = None
out['row_group_norm'] = out['row_group'].map(group_norm)
out['row_num'] = pd.to_numeric(out['row_number'].astype(str).str.extract(r'(\d+)')[0], errors='coerce').astype('Int64')
out.to_csv(os.path.join(folder, 'participants.csv'), index=False, encoding='utf-8-sig')
# список для начисления баллов: прохождения, где заполнено хотя бы одно из двух полей, по группам и номерам строк.
# student_dup = 1: та же группа и тот же номер строки уже встречались в более раннем прохождении.
# Кому начислять баллы, решает исследователь по отметкам complete, repeat_*, excl_* и analysis_ok.
st = out[(out['row_group_norm'] != '') | out['row_num'].notna()].copy()
_both = (st['row_group_norm'] != '') & st['row_num'].notna()
st['student_dup'] = 0
st.loc[_both, 'student_dup'] = st[_both].duplicated(['row_group_norm', 'row_num'], keep='first').astype(int)
_st_cols = ['row_group_norm', 'row_num', 'row_group', 'row_number', 'student_dup', 'date', 'src', 'complete', 'repeat_prior', 'repeat_dup',
            'excl_same_answers', 'age_flag', 'excl_straight', 'excl_rt_fast', 'excl_rt_slow', 'excl_blur', 'analysis_ok', 'file']
st[[c for c in _st_cols if c in st.columns]].sort_values(['row_group_norm', 'row_num'], kind='stable').to_csv(
    os.path.join(folder, 'students_points.csv'), index=False, encoding='utf-8-sig')
print('прохождений с номером строки или группой:', len(st), '->', os.path.join(folder, 'students_points.csv'),
      '; из них с тем же студентом повторно (student_dup):', int(st['student_dup'].sum()))
# версия для публикации: без кода и строки браузера, без номера строки и группы студента;
# в старых файлах убираются также имя и его хеш
OPEN_DROP = ['name', 'name_hash', 'row_number', 'row_group', 'row_group_norm', 'row_num', 'browser_id', 'user_agent', 'person_key']
out.drop(columns=[c for c in OPEN_DROP if c in out.columns]).to_csv(os.path.join(folder, 'participants_open.csv'), index=False, encoding='utf-8-sig')
print(len(out), 'прохождений ->', os.path.join(folder, 'participants.csv'), '; для анализа (analysis_ok = 1):', int(out['analysis_ok'].sum()))
# Выбывание по группам. Номер условия (cond_index) выдаётся сервером по порядку каждому, кто прошёл проверку возраста и
# начал исследование. Номера, для которых нет завершённого файла, принадлежат начавшим и не закончившим; их группа
# известна из рандомизационного списка. Разная доля выбывших в группах смещает сравнение групп, поэтому её нужно видеть.
if 'group_source' in out.columns:
    print('источник номера группы:', {k: int(v) for k, v in out['group_source'].fillna('нет').value_counts().items()})
_here = os.path.dirname(os.path.abspath(__file__))
_lst = [q for q in (os.path.join(_here, 'рандомизационный_список.csv'), os.path.join(_here, 'out', 'рандомизационный_список.csv'), 'рандомизационный_список.csv') if os.path.exists(q)]
if _lst and 'cond_index' in out.columns:
    _gl = pd.read_csv(_lst[0])['group'].astype(int).tolist()
    _dp = out[(out['group_source'] == 'datapipe')] if 'group_source' in out.columns else out
    _ci = pd.to_numeric(_dp['cond_index'], errors='coerce').dropna().astype(int)
    _ci = _ci[_ci >= 0]
    if len(_ci):
        _issued = range(int(_ci.max()) + 1); _done = set(_ci[_dp.loc[_ci.index, 'complete'] == 1])
        print('выбывание по группам (выдано номеров условия до последнего завершённого прохождения, из них завершено):')
        for g in (1, 2, 3, 4):
            _ig = [i for i in _issued if _gl[i % len(_gl)] == g]; _dg = [i for i in _ig if i in _done]
            print('  группа %d: выдано %d, завершено %d, не завершено %d (%.0f%%)' % (g, len(_ig), len(_dg), len(_ig) - len(_dg), 100.0 * (len(_ig) - len(_dg)) / max(1, len(_ig))))
        if int(_ci.max()) + 1 > len(_gl): print('  внимание: номеров условия выдано больше, чем строк в рандомизационном списке (%d); номера пошли по второму кругу' % len(_gl))
else:
    print('рандомизационный_список.csv рядом со скриптом не найден: таблица выбывания по группам не построена')
ok = out[out['analysis_ok'] == 1]
if len(ok) and 'total_time' in ok.columns:
    tt = pd.to_numeric(ok['total_time'], errors='coerce').dropna() / 60
    if len(tt):
        print('длительность прохождения, мин: медиана %.1f, 75%% %.1f, 90%% %.1f (N = %d)' % (tt.median(), tt.quantile(.75), tt.quantile(.9), len(tt)))
if len(ok):
    print(ok.groupby(['order', 'cost'])['choice'].value_counts(dropna=False))
