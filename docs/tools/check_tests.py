# -*- coding: utf-8 -*-
"""Разбор сводки сценарных тестов (run-tests.ps1 -> tests-summary.txt). Все тесты должны быть OK, их должно быть ровно 13, проверок прав 30.
Запуск: python -X utf8 -I check_tests.py [файл]"""
import sys
EXPECTED = ['rights', 'reproving', 'dogovor_vid', 'date_out', 'telegram', 'mass_idempotent', 'mass_new_month', 'salary_repost', 'print_empty', 'analysis_empty_year', 'gantt', 'attached_files', 'connected_command']


def check(text):
    got = {}
    for line in text.splitlines():
        line = line.strip().lstrip('\ufeff')
        if line.startswith('t.') and '=' in line:
            k, v = line[2:].split('=', 1)
            got[k] = v
    errs = []
    for name in EXPECTED:
        if name not in got:
            errs.append(f'нет теста {name}')
        elif got[name] != 'OK':
            errs.append(f'{name}: {got[name]}')
    if got.get('rights.count') != '30':
        errs.append(f'проверок прав {got.get("rights.count")}, ожидалось 25')
    return errs, len(EXPECTED)


if __name__ == '__main__':
    path = sys.argv[1] if len(sys.argv) > 1 else r'C:\1C-work\tests-summary.txt'
    errs, n = check(open(path, encoding='utf-8-sig').read())
    print('\n'.join(errs) if errs else f'OK: {n} тестов, 30 проверок прав')
    sys.exit(1 if errs else 0)
