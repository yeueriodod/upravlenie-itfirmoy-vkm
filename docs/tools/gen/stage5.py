# -*- coding: utf-8 -*-
"""Этап 5: печатная форма акта (общий модуль + команда на форме Реализации)."""
import sys, os, re
sys.path.insert(0, os.path.dirname(__file__))
import vkm
from vkm import *

vkm._N[0] = 500000
root = sys.argv[1]
B = os.path.join(os.path.dirname(__file__), 'bsl')
def bsl(n): return open(os.path.join(B, n), encoding='utf-8').read()
def rd(rel): return open(os.path.join(root, rel), encoding='utf-8-sig', newline='').read()
def wr(rel, s): open(os.path.join(root, rel), 'w', encoding='utf-8-sig', newline='').write(s)
def crlf(s): return s.replace('\r\n', '\n').replace('\n', '\r\n')

# модуль
write(root, 'CommonModules/ВКМ_ПечатьАкта.xml', common_module('ВКМ_ПечатьАкта', 'Печать акта (ВКМ)', server=True), bom=True)
s = rd('CommonModules/ВКМ_ПечатьАкта.xml')
s = s.replace('<ExternalConnection>false</ExternalConnection>', '<ExternalConnection>true</ExternalConnection>')
wr('CommonModules/ВКМ_ПечатьАкта.xml', s)
register_in_config(root, 'CommonModule', 'ВКМ_ПечатьАкта')
write_bsl(root, 'CommonModules/ВКМ_ПечатьАкта/Ext/Module.bsl', bsl('ВКМ_ПечатьАкта.bsl'))

# команда на форме
rel = 'Documents/РеализацияТоваровУслуг/Forms/ФормаДокумента/Ext/Form.xml'
s = rd(rel)
if 'ВКМ_ПечатьАкта' not in s:
    nl = '\r\n' if '\r\n' in s else '\n'
    ids = Ids(max(int(x) for x in re.findall(r'id="(\d+)"', s)) + 1)
    btn = ''.join('\t' + l + '\n' for l in button(ids, 'ВКМ_ПечатьАкта', 'ВКМ_ПечатьАкта', 3).rstrip('\n').split('\n'))
    i = s.index('\t\t</ChildItems>' + nl + '\t</AutoCommandBar>')
    s = s[:i] + btn.replace('\n', nl) + s[i:]
    cmd = (f'\t\tCOMMAND'.replace('COMMAND', f'<Command name="ВКМ_ПечатьАкта" id="{ids()}">') + '\n' + title_xml('Печать акта', 3)
           + '\t\t\t<Action>ВКМ_ПечатьАкта</Action>\n\t\t</Command>\n')
    j = s.index('\t\t</Command>' + nl + '\t</Commands>')
    j += len('\t\t</Command>' + nl)
    s = s[:j] + cmd.replace('\n', nl) + s[j:]
    wr(rel, s)
    rel_m = 'Documents/РеализацияТоваровУслуг/Forms/ФормаДокумента/Ext/Form/Module.bsl'
    m = rd(rel_m)
    m = m.rstrip() + crlf('''

// ВКМ_ начало
&НаКлиенте
Процедура ВКМ_ПечатьАкта(Команда)
	
	Если Объект.Ссылка.Пустая() Или Модифицированность Тогда
		ПоказатьПредупреждение(, НСтр("ru = 'Сначала запишите документ.'"));
		Возврат;
	КонецЕсли;
	
	Док = ВКМ_АктНаСервере(Объект.Ссылка);
	Док.Показать(НСтр("ru = 'Акт выполненных работ'"));
	
КонецПроцедуры

&НаСервереБезКонтекста
Функция ВКМ_АктНаСервере(Акт)
	Возврат ВКМ_ПечатьАкта.ТабличныйДокументАкта(Акт);
КонецФункции
// ВКМ_ конец
''')
    wr(rel_m, m)
# подсистема
p = 'Subsystems/ВКМ_ДобавленныеОбъекты.xml'
s = rd(p)
if 'ВКМ_ПечатьАкта' not in s:
    k = s.index('<xr:Item xsi:type="xr:MDObjectRef">CommonModule.ВКМ_Телеграм')
    k = s.rindex('\n', 0, k) + 1
    line = s[k:s.index('\n', k) + 1]
    s = s[:k] + line.replace('ВКМ_Телеграм', 'ВКМ_ПечатьАкта') + s[k:]
    wr(p, s)
print('stage5 ok')
