# -*- coding: utf-8 -*-
"""Этап 8: анализ графика отпусков (общий модуль + обработка с формой). Запускать после stage3."""
import sys, os, re
sys.path.insert(0, os.path.dirname(__file__))
import vkm
from vkm import *

vkm._N[0] = 800000
root = sys.argv[1]
B = os.path.join(os.path.dirname(__file__), 'bsl')
def bsl(n): return open(os.path.join(B, n), encoding='utf-8').read()
def rd(rel): return open(os.path.join(root, rel), encoding='utf-8-sig', newline='').read()
def wr(rel, s): open(os.path.join(root, rel), 'w', encoding='utf-8-sig', newline='').write(s)

write(root, 'CommonModules/ВКМ_АнализГрафика.xml', common_module('ВКМ_АнализГрафика', 'Анализ графика отпусков (ВКМ)', server=True), bom=True)
s = rd('CommonModules/ВКМ_АнализГрафика.xml')
wr('CommonModules/ВКМ_АнализГрафика.xml', s.replace('<ExternalConnection>false</ExternalConnection>', '<ExternalConnection>true</ExternalConnection>'))
register_in_config(root, 'CommonModule', 'ВКМ_АнализГрафика')
write_bsl(root, 'CommonModules/ВКМ_АнализГрафика/Ext/Module.bsl', bsl('ВКМ_АнализГрафика.bsl'))

DP = 'ВКМ_АнализГрафикаОтпусков'  # прежняя обработка с таблицей: заменена формой документа АнализГрафика (stage6), удаляется
import shutil
shutil.rmtree(os.path.join(root, 'DataProcessors', DP), ignore_errors=True)
if os.path.exists(os.path.join(root, 'DataProcessors', DP + '.xml')):
    os.remove(os.path.join(root, 'DataProcessors', DP + '.xml'))
cfg = rd('Configuration.xml')
wr('Configuration.xml', re.sub(r'[ \t]*<DataProcessor>' + DP + r'</DataProcessor>\r?\n', '', cfg))

for name in ('ВКМ_ОбслуживаниеКлиентов', 'ВКМ_ДобавленныеОбъекты'):
    rel = f'Subsystems/{name}.xml'
    s = rd(rel)
    nl = '\r\n' if '\r\n' in s else '\n'
    s = re.sub(r'[ \t]*<xr:Item xsi:type="xr:MDObjectRef">DataProcessor\.' + DP + r'</xr:Item>\r?\n', '', s)
    for item in ('CommonModule.ВКМ_АнализГрафика',):
        if item not in s and name == 'ВКМ_ДобавленныеОбъекты':
            s = s.replace('\t\t\t</Content>', f'\t\t\t\t<xr:Item xsi:type="xr:MDObjectRef">{item}</xr:Item>{nl}\t\t\t</Content>', 1)
    wr(rel, s)
print('stage8 ok')
