#!/bin/sh
# Порядок важен: stage3 перезаписывает документ ВКМ_ГрафикОтпусков, stage6 и stage7 после него дописывают формы.
# Использование: build_all.sh <папка xml-work> (там уже лежит исходная выгрузка конфигурации)
PY=${PY:-python}
for s in stage1 stage2 stage3 stage4 stage5 stage6 stage7 stage8 stage9 stage10; do $PY -X utf8 -I "$(dirname "$0")/$s.py" "$1" || exit 1; done
