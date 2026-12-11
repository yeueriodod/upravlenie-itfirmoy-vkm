# -*- coding: utf-8 -*-
"""Этап 2: автозаполнение Реализации, форма договора, обработка массового создания актов."""
import sys, os, re
sys.path.insert(0, os.path.dirname(__file__))
import vkm
from vkm import *

vkm._N[0] = 100000  # свой диапазон идентификаторов, не пересекается с этапом 1
root = sys.argv[1]
B = os.path.join(os.path.dirname(__file__), 'bsl')


def bsl(name):
    return open(os.path.join(B, name), encoding='utf-8').read()


def rd(rel):
    return open(os.path.join(root, rel), encoding='utf-8-sig', newline='').read()


def wr(rel, s):
    open(os.path.join(root, rel), 'w', encoding='utf-8-sig', newline='').write(s)


def crlf(s):
    return s.replace('\r\n', '\n').replace('\n', '\r\n')


# --- 1. Реализация: процедура автозаполнения в модуле объекта ---
rel = 'Documents/РеализацияТоваровУслуг/Ext/ObjectModule.bsl'
s = rd(rel)
if 'ВКМ_ВыполнитьАвтозаполнение' not in s:
    i = s.rfind('#КонецЕсли')
    s = s[:i] + crlf(bsl('Realizaciya.autozapolnenie.bsl')) + s[i:]
    wr(rel, s)

# --- 2. Реализация: команда «Заполнить» на форме документа ---
rel = 'Documents/РеализацияТоваровУслуг/Forms/ФормаДокумента/Ext/Form.xml'
s = rd(rel)
if 'ВКМ_Заполнить' not in s:
    nl = '\r\n' if '\r\n' in s else '\n'
    ids = Ids(max(int(x) for x in re.findall(r'id="(\d+)"', s)) + 1)
    btn = button(ids, 'ВКМ_Заполнить', 'ВКМ_Заполнить', 3)
    s = s.replace('\t<AutoCommandBar name="ФормаКоманднаяПанель" id="-1"/>',
                  '\t<AutoCommandBar name="ФормаКоманднаяПанель" id="-1">\n\t\t<ChildItems>\n' + btn.replace('\n\t', '\n\t\t').replace('\t<Button', '\t\t<Button', 1).rstrip('\t') + '\t\t</ChildItems>\n\t</AutoCommandBar>'.replace('\n', '\n'), 1) \
        if False else s
    bar_old = '\t<AutoCommandBar name="ФормаКоманднаяПанель" id="-1"/>'
    bar_new = ('\t<AutoCommandBar name="ФормаКоманднаяПанель" id="-1">\n\t\t<ChildItems>\n'
               + ''.join('\t' + l + '\n' for l in btn.rstrip('\n').split('\n'))
               + '\t\t</ChildItems>\n\t</AutoCommandBar>')
    assert bar_old.replace('\n', nl) in s
    s = s.replace(bar_old, bar_new.replace('\n', nl), 1)
    cmd = (f'\t<Commands>\n\t\t<Command name="ВКМ_Заполнить" id="{ids()}">\n' + title_xml('Заполнить', 3)
           + '\t\t\t<ToolTip>\n\t\t\t\t<v8:item>\n\t\t\t\t\t<v8:lang>ru</v8:lang>\n\t\t\t\t\t<v8:content>Автозаполнение по договору абонентского обслуживания</v8:content>\n\t\t\t\t</v8:item>\n\t\t\t</ToolTip>\n'
           + '\t\t\t<Action>ВКМ_Заполнить</Action>\n\t\t</Command>\n\t</Commands>\n')
    s = s.replace('</Attributes>' + nl, '</Attributes>' + nl + cmd.replace('\n', nl), 1)
    wr(rel, s)
    rel_m = 'Documents/РеализацияТоваровУслуг/Forms/ФормаДокумента/Ext/Form/Module.bsl'
    m = rd(rel_m)
    if 'ВКМ_Заполнить' not in m:
        wr(rel_m, m.rstrip() + crlf('\n' + bsl('Realizaciya.form.bsl')))

# --- 3. Форма элемента договора ---
FN = 'ВКМ_ФормаЭлемента'
ids = Ids(1)
body = '\t<AutoCommandBar name="ФормаКоманднаяПанель" id="-1">\n\t\t<Autofill>true</Autofill>\n\t</AutoCommandBar>\n'
body += '\t<Events>\n\t\t<Event name="OnCreateAtServer">ПриСозданииНаСервере</Event>\n\t</Events>\n\t<ChildItems>\n'
body += input_field(ids, 'Владелец', 'Объект.Owner', 2)
body += input_field(ids, 'Наименование', 'Объект.Description', 2)
body += input_field(ids, 'Организация', 'Объект.Организация', 2)
body += input_field(ids, 'ВидДоговора', 'Объект.ВидДоговора', 2,
                    extra='\t\t\t<Events>\n\t\t\t\t<Event name="OnChange">ВидДоговораПриИзменении</Event>\n\t\t\t</Events>\n')
g1, g2 = ids(), ids()
body += (f'\t\t<UsualGroup name="ВКМ_ГруппаАбонентскоеОбслуживание" id="{g1}">\n' + title_xml('Абонентское обслуживание', 3)
         + '\t\t\t<Group>Vertical</Group>\n\t\t\t<Representation>None</Representation>\n'
         + f'\t\t\t<ExtendedTooltip name="ВКМ_ГруппаАбонентскоеОбслуживаниеРасширеннаяПодсказка" id="{g2}"/>\n\t\t\t<ChildItems>\n'
         + input_field(ids, 'ВКМ_ДатаНачала', 'Объект.ВКМ_ДатаНачала', 4)
         + input_field(ids, 'ВКМ_ДатаОкончания', 'Объект.ВКМ_ДатаОкончания', 4)
         + input_field(ids, 'ВКМ_АбонентскаяПлата', 'Объект.ВКМ_АбонентскаяПлата', 4)
         + input_field(ids, 'ВКМ_СтоимостьЧаса', 'Объект.ВКМ_СтоимостьЧаса', 4)
         + '\t\t\t</ChildItems>\n\t\t</UsualGroup>\n')
body += ('\t</ChildItems>\n\t<Attributes>\n\t\t<Attribute name="Объект" id="1000">\n\t\t\t<Type>\n\t\t\t\t<v8:Type>cfg:CatalogObject.ДоговорыКонтрагентов</v8:Type>\n\t\t\t</Type>\n'
         '\t\t\t<MainAttribute>true</MainAttribute>\n\t\t\t<SavedData>true</SavedData>\n\t\t</Attribute>\n\t</Attributes>\n')
write(root, f'Catalogs/ДоговорыКонтрагентов/Forms/{FN}.xml', form_descriptor(FN, 'Форма элемента (ВКМ)'), bom=True)
write(root, f'Catalogs/ДоговорыКонтрагентов/Forms/{FN}/Ext/Form.xml', form_xml(body), bom=True)
write_bsl(root, f'Catalogs/ДоговорыКонтрагентов/Forms/{FN}/Ext/Form/Module.bsl', bsl('Dogovor.form.bsl'))
rel = 'Catalogs/ДоговорыКонтрагентов.xml'
s = rd(rel)
if FN not in s:
    s = s.replace('<DefaultObjectForm/>', f'<DefaultObjectForm>Catalog.ДоговорыКонтрагентов.Form.{FN}</DefaultObjectForm>', 1)
    nl = '\r\n' if '\r\n' in s else '\n'
    forms = list(re.finditer(r'[ \t]*<Form>[^<]*</Form>\r?\n', s))
    line = f'\t\t\t<Form>{FN}</Form>{nl}'
    if forms:
        pos = forms[-1].end()
    else:
        pos = s.rfind('</ChildObjects>')
        pos = s.rfind('\n', 0, pos) + 1
    s = s[:pos] + line + s[pos:]
    wr(rel, s)

# --- 4. Обработка массового создания актов ---
DP = 'ВКМ_МассовоеСозданиеАктов'
ts = tabular('DataProcessor', DP, 'Акты', 'Акты',
             attr_xml('Attribute', 'Договор', 'Договор', T_ref('Catalog', 'ДоговорыКонтрагентов'), 5, 'tp')
             + attr_xml('Attribute', 'Реализация', 'Реализация', T_ref('Document', 'РеализацияТоваровУслуг'), 5, 'tp')
             + attr_xml('Attribute', 'Ошибка', 'Ошибка', T_str(300), 5, 'tp'))
write(root, f'DataProcessors/{DP}.xml',
      dataprocessor(DP, 'Массовое создание актов', attr_xml('Attribute', 'Период', 'Период (месяц)', T_date(), 3, 'tp'), ts, forms=['Форма']), bom=True)
register_in_config(root, 'DataProcessor', DP)
write_bsl(root, f'DataProcessors/{DP}/Ext/ManagerModule.bsl', bsl('MassActs.manager.bsl'))
write_bsl(root, f'DataProcessors/{DP}/Ext/ObjectModule.bsl', '')

ids = Ids(1)
body = '\t<AutoCommandBar name="ФормаКоманднаяПанель" id="-1">\n\t\t<ChildItems>\n'
body += ''.join('\t' + l + '\n' for l in button(ids, 'СоздатьАкты', 'СоздатьАкты', 3, default=True).rstrip('\n').split('\n'))
body += '\t\t</ChildItems>\n\t</AutoCommandBar>\n'
body += '\t<Events>\n\t\t<Event name="OnCreateAtServer">ПриСозданииНаСервере</Event>\n\t</Events>\n\t<ChildItems>\n'
body += input_field(ids, 'Период', 'Объект.Период', 2, extra='\t\t\t<EditFormat>\n\t\t\t\t<v8:item>\n\t\t\t\t\t<v8:lang>ru</v8:lang>\n\t\t\t\t\t<v8:content>ДФ=''MMMM yyyy''</v8:content>\n\t\t\t\t</v8:item>\n\t\t\t</EditFormat>\n')
t1, t2, t3 = ids(), ids(), ids()
body += (f'\t\t<Table name="Акты" id="{t1}">\n\t\t\t<ReadOnly>true</ReadOnly>\n\t\t\t<DataPath>Объект.Акты</DataPath>\n'
         f'\t\t\t<ContextMenu name="АктыКонтекстноеМеню" id="{t2}"/>\n'
         f'\t\t\t<AutoCommandBar name="АктыКоманднаяПанель" id="{t3}">\n\t\t\t\t<Autofill>false</Autofill>\n\t\t\t</AutoCommandBar>\n'
         f'\t\t\t<ExtendedTooltip name="АктыРасширеннаяПодсказка" id="{ids()}"/>\n\t\t\t<ChildItems>\n'
         + input_field(ids, 'АктыДоговор', 'Объект.Акты.Договор', 4)
         + input_field(ids, 'АктыРеализация', 'Объект.Акты.Реализация', 4)
         + input_field(ids, 'АктыОшибка', 'Объект.Акты.Ошибка', 4)
         + '\t\t\t</ChildItems>\n\t\t</Table>\n')
body += ('\t</ChildItems>\n\t<Attributes>\n\t\t<Attribute name="Объект" id="1000">\n\t\t\t<Type>\n\t\t\t\t<v8:Type>cfg:DataProcessorObject.ВКМ_МассовоеСозданиеАктов</v8:Type>\n\t\t\t</Type>\n'
         '\t\t\t<MainAttribute>true</MainAttribute>\n\t\t</Attribute>\n\t</Attributes>\n'
         '\t<Commands>\n\t\t<Command name="СоздатьАкты" id="1001">\n' + title_xml('Создать акты', 3)
         + '\t\t\t<Action>СоздатьАкты</Action>\n\t\t</Command>\n\t</Commands>\n')
write(root, f'DataProcessors/{DP}/Forms/Форма.xml', form_descriptor('Форма', 'Форма'), bom=True)
write(root, f'DataProcessors/{DP}/Forms/Форма/Ext/Form.xml', form_xml(body), bom=True)
write_bsl(root, f'DataProcessors/{DP}/Forms/Форма/Ext/Form/Module.bsl', bsl('MassActs.form.bsl'))

# --- 5. Подсистемы: добавить обработку ---
for name in ('ВКМ_ОбслуживаниеКлиентов', 'ВКМ_ДобавленныеОбъекты'):
    rel = f'Subsystems/{name}.xml'
    s = rd(rel)
    item = 'DataProcessor.ВКМ_МассовоеСозданиеАктов'
    if item not in s:
        nl = '\r\n' if '\r\n' in s else '\n'
        s = s.replace('\t\t\t</Content>', f'\t\t\t\t<xr:Item xsi:type="xr:MDObjectRef">{item}</xr:Item>{nl}\t\t\t</Content>', 1)
        wr(rel, s)

print('stage2 ok')

# --- 6. Реализация: реквизит Основание необязателен (акты по абонентским договорам создаются без заказа) ---
rel = 'Documents/РеализацияТоваровУслуг.xml'
s = rd(rel)
m = re.search(r'(<Name>Основание</Name>.*?<FillChecking>)ShowError(</FillChecking>)', s, re.S)
if m:
    s = s[:m.start()] + m.group(1) + 'DontCheck' + m.group(2) + s[m.end():]
    wr(rel, s)
print('stage2 osnovanie ok')
