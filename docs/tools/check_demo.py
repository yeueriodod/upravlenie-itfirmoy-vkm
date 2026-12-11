# -*- coding: utf-8 -*-
"""Независимая проверка сводки демоданных (tools/test-demo.ps1 -> demo-summary.txt).
Ожидаемые числа считаются здесь заново из правил ТЗ, а не берутся из 1С.
Запуск: python -X utf8 -I check_demo.py [файл-сводки] ; --selftest: отрицательный контроль проверялки.
"""
import sys, datetime


def parse(path):
    d = {}
    for line in open(path, encoding='utf-8-sig'):
        line = line.strip()
        if '=' in line:
            k, v = line.split('=', 1)
            d[k] = v
    return d


def num(s):
    return float(s.replace('\xa0', '').replace(' ', '').replace(',', '.'))


def weekdays(y, m):
    d = datetime.date(y, m, 1)
    n = 0
    while d.month == m:
        if d.weekday() < 5:
            n += 1
        d += datetime.timedelta(days=1)
    return n


def expected():
    e = {}
    rates = {i: 1500 + 100 * (i + 1) for i in range(5)}      # договор -> ставка часа
    abon = {i: 10000 + 2500 * (i + 1) for i in range(5)}     # договор -> абонплата
    hours_total = rate_sum = nov_rate_sum = 0
    for m in (9, 10, 11):
        for n in range(1, 13):
            c = (n + m) % 5
            h = 1 + 2 + 3
            hours_total += h
            rate_sum += h * rates[c]
            if m == 11:
                nov_rate_sum += h * rates[c]
    e['sum.ЧасыКлиентам'] = hours_total
    e['sum.СуммаКлиентам'] = rate_sum
    e['sum.ВыработкаСотрудников'] = rate_sum * 0.20           # проценты специалистов 20%, у остальных 0 и документов нет
    e['sum.АктыУслуги'] = sum(abon.values()) + nov_rate_sum   # 5 актов за ноябрь: абонплата + работы месяца
    # Сидорова: специалист №2 (индекс 1) = (n+m)%3 == 1
    sid_nov_rates = sum(6 * rates[(n + 11) % 5] for n in range(1, 13) if (n + 11) % 3 == 1)
    e['sidorova.nov.Оклад'] = round(30000 * (30 - 7) / 30, 2)
    e['sidorova.nov.ПроцентОтРабот'] = round(sid_nov_rates * 0.20, 2)
    base = {}
    for m in (9, 10):
        r = sum(6 * rates[(n + m) % 5] for n in range(1, 13) if (n + m) % 3 == 1)
        base[m] = 30000 + round(r * 0.20, 2)
        e[f'sidorova.base.{m}'] = base[m]
    avg = (base[9] + base[10]) / (weekdays(2026, 9) + weekdays(2026, 10))
    e['sidorova.nov.Отпуск'] = round(avg * 7, 2)
    return e


def check(got, exp):
    errs = []
    for k, v in exp.items():
        if k not in got:
            errs.append(f'нет ключа {k}')
        elif abs(num(got[k]) - v) > 0.011:
            errs.append(f'{k}: в базе {got[k]}, ожидалось {v:.2f}')
    # инварианты расчёта
    осн, доп, уд = num(got['sum.Основные']), num(got['sum.Дополнительные']), num(got['sum.Удержания'])
    if abs(уд - (осн + доп) * 0.13) > 1.0:
        errs.append(f'НДФЛ не 13%: удержано {уд}, от базы {(осн + доп) * 0.13:.2f}')
    ост = осн + доп - уд - num(got['sum.Выплаты'])
    if abs(num(got['sum.ВзаиморасчетыОстаток']) - ост) > 0.011:
        errs.append(f'остаток взаиморасчётов {got["sum.ВзаиморасчетыОстаток"]}, ожидалось {ост:.2f}')
    for k in ('rows.ВыполненныеКлиентуРаботы', 'rows.ВыполненныеСотрудникомРаботы', 'posted.Обслуживание'):
        if num(got[k]) != 36:
            errs.append(f'{k}: {got[k]}, ожидалось 36')
    for k, mn in (('count.Справочник.Пользователи', 5), ('count.Справочник.Контрагенты', 5), ('count.Справочник.ДоговорыКонтрагентов', 5),
                  ('count.Справочник.Номенклатура', 5), ('count.Документ.РеализацияТоваровУслуг', 5), ('count.Документ.ВКМ_ОбслуживаниеКлиента', 5),
                  ('count.Документ.ВКМ_НачислениеЗарплаты', 3), ('count.Документ.ВКМ_НачислениеФиксированныхПремий', 3),
                  ('count.Документ.ВКМ_ВыплатаЗарплаты', 2)):
        if num(got[k]) < mn:
            errs.append(f'{k}: {got[k]} меньше {mn}')
    for k in ('report.ВКМ_ВыработкаСпециалистов', 'report.ВКМ_АнализВыставленныхАктов', 'report.ВКМ_РасчетыССотрудниками', 'report.ВКМ_РасходЗапланированныхОтпусков'):
        if k not in got or num(got[k]) < 10:
            errs.append(f'{k}: строк {got.get(k)}, ожидалось не менее 10')
    # график отпусков: суммы календарных дней по сотрудникам считаются из дат в тексте демо-модуля
    import re, os
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen', 'bsl', 'ВКМ_ЗаполнениеДемоданных.bsl'), encoding='utf-8').read()
    per = {}
    for who, a, b in re.findall(r'Структура\("Сотрудник, Начало, Конец", ([^,]+), Дата\((\d+), (\d+), (\d+)\), Дата\((\d+), (\d+), (\d+)\)\)', src) if False else []:
        pass
    for m in re.finditer(r'Структура\("Сотрудник, Начало, Конец", ([^,]+), Дата\((\d+), (\d+), (\d+)\), Дата\((\d+), (\d+), (\d+)\)\)', src):
        d1 = datetime.date(int(m.group(2)), int(m.group(3)), int(m.group(4)))
        d2 = datetime.date(int(m.group(5)), int(m.group(6)), int(m.group(7)))
        per[m.group(1)] = per.get(m.group(1), 0) + (d2 - d1).days + 1
    for k, v in (('vacation.employees', len(per)), ('vacation.over28', sum(1 for x in per.values() if x > 28)), ('vacation.max', max(per.values()))):
        if k not in got or num(got[k]) != v:
            errs.append(f'{k}: в базе {got.get(k)}, ожидалось {v}')
    # анализ графика: помесячная сетка считается заново из дат демо-модуля
    NAMES = {'Специалисты[0]': 'Специалист Петров', 'Специалисты[1]': 'Специалист Сидорова', 'Специалисты[2]': 'Специалист Кузнецов',
             'Менеджер': 'Менеджер Орлова', 'Бухгалтер': 'Бухгалтер Лебедева', 'Кадровик': 'Кадровик Соколова'}
    grid = {}
    for m in re.finditer(r'Структура\("Сотрудник, Начало, Конец", ([^,]+(?:\[\d\])?), Дата\((\d+), (\d+), (\d+)\), Дата\((\d+), (\d+), (\d+)\)\)', src):
        who = NAMES[m.group(1)]
        d = datetime.date(int(m.group(2)), int(m.group(3)), int(m.group(4)))
        end = datetime.date(int(m.group(5)), int(m.group(6)), int(m.group(7)))
        row = grid.setdefault(who, [0] * 12)
        while d <= end:
            row[d.month - 1] += 1
            d += datetime.timedelta(days=1)
    exp_rows = []
    for who in sorted(grid):
        row = grid[who]
        exp_rows.append([who] + [str(x) if x else '' for x in row] + [str(sum(row)), 'Да' if sum(row) > 28 else '', ''])
    got_rows = [got[k].split(',') for k in sorted((k for k in got if k.startswith('analysis.')), key=lambda k: int(k.split('.')[1]))]
    if got_rows != exp_rows:
        errs.append(f'анализ графика: в базе {got_rows}, ожидалось {exp_rows}')
    ROLES = {'Специалист': (['ВКМ_РаботаСОбслуживаниемКлиентов'], ['ВКМ_МассовоеСозданиеАктов', 'ПолныеПрава']),
             'Менеджер': (['ВКМ_РаботаСОбслуживаниемКлиентов'], ['ВКМ_МассовоеСозданиеАктов', 'ПолныеПрава']),
             'Бухгалтер': (['ВКМ_МассовоеСозданиеАктов', 'ВКМ_ПросмотрОтчетаАнализВыставленныхАктов'], ['ВКМ_РаботаСОбслуживаниемКлиентов', 'ПолныеПрава']),
             'Кадровик': (['ВКМ_ПросмотрОтчетаРасчетыССотрудниками'], ['ВКМ_МассовоеСозданиеАктов', 'ПолныеПрава']),
             'Администратор': (['ПолныеПрава'], [])}
    for who, (must, mustnot) in ROLES.items():
        have = set(got.get('roles.' + who, '').split(';'))
        for r in must:
            if r not in have:
                errs.append(f'роли {who}: нет {r}')
        for r in mustnot:
            if r in have:
                errs.append(f'роли {who}: не должно быть {r}')
    txt = got.get('print.text', '').replace(chr(160), ' ')
    tot = f"{num(got['print.sum']):,.2f}".replace(',', ' ').replace('.', ',') if 'print.sum' in got else None
    if tot is None or (' | ' + tot) not in txt:
        errs.append(f'печать акта: итог {tot} не найден в тексте формы')
    if 'рубл' not in txt or 'копе' not in txt or 'Исполнитель' not in txt or 'Заказчик' not in txt:
        errs.append('печать акта: нет суммы прописью или блока подписей')
    if not got.get('negative', '').startswith('отклонено'):
        errs.append(f'отрицательный контроль не сработал: {got.get("negative")}')
    return errs


if __name__ == '__main__':
    exp = expected()
    if '--selftest' in sys.argv:
        got = parse(sys.argv[sys.argv.index('--selftest') + 1])
        got['sum.СуммаКлиентам'] = '1.00'          # заведомо неверное значение
        got['negative'] = 'ПРОВЕДЁН'
        errs = check(got, exp)
        ok = len(errs) >= 2
        print('selftest:', 'проверялка ловит неверные данные' if ok else 'ПРОВЕРЯЛКА СЛЕПА', errs)
        sys.exit(0 if ok else 1)
    path = sys.argv[1] if len(sys.argv) > 1 else r'C:\1C-work\demo-summary.txt'
    got = parse(path)
    errs = check(got, exp)
    print('\n'.join(errs) if errs else f'OK: {len(exp)} ожидаемых значений и инварианты сошлись')
    sys.exit(1 if errs else 0)
