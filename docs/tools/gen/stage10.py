# -*- coding: utf-8 -*-
"""Этап 10: подсистемы БСП для документа ВКМ_ОбслуживаниеКлиента.
1) Присоединённые файлы: справочник ВКМ_ОбслуживаниеКлиентаПрисоединенныеФайлы (клон штатного справочника БСП), регистрация
   в определяемых типах и подписке на событие, команда "Файлы" на форме документа.
2) Подключаемые команды: вид команд, команда "Заполнить часы к оплате по факту", форма списка и форма документа.
Запускать после stage7."""
import sys, os, re, uuid, shutil
sys.path.insert(0, os.path.dirname(__file__))
import vkm
from vkm import *

vkm._N[0] = 1000000
root = sys.argv[1]
B = os.path.join(os.path.dirname(__file__), 'bsl')
def bsl(n): return open(os.path.join(B, n), encoding='utf-8').read()
def rd(rel): return open(os.path.join(root, rel), encoding='utf-8-sig', newline='').read()
def wr(rel, s): open(os.path.join(root, rel), 'w', encoding='utf-8-sig', newline='').write(s)

DOC = 'ВКМ_ОбслуживаниеКлиента'
CAT = DOC + 'ПрисоединенныеФайлы'
SRC = 'ЗаказПокупателяПрисоединенныеФайлы'
NS = uuid.UUID('6f1c5b8e-2a47-4c1d-9a10-3b9d5e7a1c01')


def clone_text(s):
    s = s.replace(SRC, CAT).replace('DocumentRef.ЗаказПокупателя', f'DocumentRef.{DOC}')
    s = s.replace('Заказ покупателя', 'Обслуживание клиента').replace('заказа покупателя', 'обслуживания клиента')
    s = s.replace('Заказы покупателей', 'Обслуживание клиентов')
    return s


# ---------- 1. каталог присоединённых файлов ----------
src_xml = open(os.path.join(root, 'Catalogs', SRC + '.xml'), encoding='utf-8-sig', newline='').read()
mp = {}
def newguid(m):
    g = m.group(0)
    if g not in mp:
        mp[g] = str(uuid.uuid5(NS, CAT + g))
    return mp[g]
x = clone_text(src_xml)
x = GUID_RE.sub(newguid, x)
write(root, f'Catalogs/{CAT}.xml', x.replace('\r\n', '\n'), bom=True)
for m in ('ManagerModule', 'ObjectModule'):
    t = open(os.path.join(root, 'Catalogs', SRC, 'Ext', m + '.bsl'), encoding='utf-8-sig', newline='').read()
    write_bsl(root, f'Catalogs/{CAT}/Ext/{m}.bsl', clone_text(t))
register_in_config(root, 'Catalog', CAT)


def add_type_after(rel, old_line_pat, new_token):
    """Дублирует строку с типом старого каталога строкой с типом нового (если ещё нет)."""
    s = rd(rel)
    if new_token in s:
        return
    m = re.search(r'([ \t]*)(<v8:Type>' + old_line_pat + r'</v8:Type>)(\r?\n)', s)
    assert m, (rel, old_line_pat)
    line = m.group(1) + f'<v8:Type>{new_token}</v8:Type>' + m.group(3)
    wr(rel, s[:m.end()] + line + s[m.end():])


add_type_after('DefinedTypes/ВладелецПрисоединенныхФайлов.xml', 'cfg:DocumentRef\\.ЗаказПокупателя', f'cfg:DocumentRef.{DOC}')
add_type_after('DefinedTypes/ПрисоединенныйФайл.xml', 'cfg:CatalogRef\\.' + SRC, f'cfg:CatalogRef.{CAT}')
add_type_after('DefinedTypes/ПрисоединенныйФайлОбъект.xml', 'cfg:CatalogObject\\.' + SRC, f'cfg:CatalogObject.{CAT}')
add_type_after('EventSubscriptions/ОпределитьФормуПрисоединенногоФайла.xml', 'cfg:CatalogManager\\.' + SRC, f'cfg:CatalogManager.{CAT}')

# ---------- 2. подключаемые команды БСП: вид команд и сама команда ----------
rel = 'CommonModules/ПодключаемыеКомандыПереопределяемый/Ext/Module.bsl'
s = rd(rel)
if 'ВКМ_Действия' not in s:
    nl = '\r\n' if '\r\n' in s else '\n'
    kind = ('Процедура ПриОпределенииВидовПодключаемыхКоманд(ВидыПодключаемыхКоманд) Экспорт\n\t\n'
            '\t// ВКМ: действия по документам обслуживания клиентов.\n'
            '\tВид = ВидыПодключаемыхКоманд.Добавить();\n'
            '\tВид.Имя         = "ВКМ_Действия";\n'
            '\tВид.ИмяПодменю  = "ПодменюВКМДействия";\n'
            '\tВид.Заголовок   = НСтр("ru = \'Действия\'");\n'
            '\tВид.Картинка    = БиблиотекаКартинок.Печать;\n'
            '\tВид.Отображение = ОтображениеКнопки.КартинкаИТекст;\n'
            '\tВид.Порядок     = 50;\n').replace('\n', nl)
    s = s.replace('Процедура ПриОпределенииВидовПодключаемыхКоманд(ВидыПодключаемыхКоманд) Экспорт' + nl, kind, 1)
    cmd = ('Процедура ПриОпределенииКомандПодключенныхКОбъекту(НастройкиФормы, Источники, ПодключенныеОтчетыИОбработки, Команды) Экспорт\n\t\n'
           '\t// ВКМ: команды документа "Обслуживание клиента" в форме документа и в форме списка.\n'
           '\tЕсли СтрНачинаетсяС(НастройкиФормы.ИмяФормы, "Документ.ВКМ_ОбслуживаниеКлиента.") Тогда\n'
           '\t\tДокументы.ВКМ_ОбслуживаниеКлиента.ДобавитьПодключаемыеКоманды(Команды);\n'
           '\tКонецЕсли;\n').replace('\n', nl)
    s = s.replace('Процедура ПриОпределенииКомандПодключенныхКОбъекту(НастройкиФормы, Источники, ПодключенныеОтчетыИОбработки, Команды) Экспорт' + nl, cmd, 1)
    wr(rel, s)
CM = 'ВКМ_ПодключаемыеКомандыКлиент'
write(root, f'CommonModules/{CM}.xml', common_module(CM, 'Подключаемые команды (клиент, ВКМ)', server=False, client=True), bom=True)
register_in_config(root, 'CommonModule', CM)
write_bsl(root, f'CommonModules/{CM}/Ext/Module.bsl', bsl('ВКМ_ПодключаемыеКомандыКлиент.bsl'))
rel_s = 'Subsystems/ВКМ_ДобавленныеОбъекты.xml'
ss = rd(rel_s)
if 'CommonModule.' + CM not in ss:
    nl = '\r\n' if '\r\n' in ss else '\n'
    ss = ss.replace('\t\t\t</Content>', f'\t\t\t\t<xr:Item xsi:type="xr:MDObjectRef">CommonModule.{CM}</xr:Item>{nl}\t\t\t</Content>', 1)
    wr(rel_s, ss)
write_bsl(root, f'Documents/{DOC}/Ext/ManagerModule.bsl', bsl('ВКМ_ОбслуживаниеКлиента.manager.bsl'))

# ---------- 3. форма документа: команда "Файлы" и подключаемые команды ----------
FD = f'Documents/{DOC}/Forms/ФормаДокумента'
f = rd(FD + '/Ext/Form.xml')
if 'name="Файлы"' not in f:
    ids = Ids(5000)
    bar_old = '\t<AutoCommandBar name="ФормаКоманднаяПанель" id="-1">\n\t\t<Autofill>true</Autofill>\n\t</AutoCommandBar>\n'
    assert bar_old in f.replace('\r\n', '\n')
    f = f.replace('\r\n', '\n')
    btn = ''.join('\t' + l + '\n' for l in button(ids, 'Файлы', 'Файлы', 3).rstrip('\n').split('\n'))
    bar_new = ('\t<AutoCommandBar name="ФормаКоманднаяПанель" id="-1">\n\t\t<Autofill>true</Autofill>\n\t\t<ChildItems>\n' + btn + '\t\t</ChildItems>\n\t</AutoCommandBar>\n')
    f = f.replace(bar_old, bar_new)
    f = f.replace('\t\t<Event name="OnCreateAtServer">ПриСозданииНаСервере</Event>\n',
                  '\t\t<Event name="OnCreateAtServer">ПриСозданииНаСервере</Event>\n\t\t<Event name="OnReadAtServer">ПриЧтенииНаСервере</Event>\n\t\t<Event name="AfterWrite">ПослеЗаписи</Event>\n')
    cmds = ('\t<Commands>\n\t\t<Command name="Файлы" id="5100">\n' + title_xml('Файлы', 3)
            + '\t\t\t<ToolTip>\n\t\t\t\t<v8:item>\n\t\t\t\t\t<v8:lang>ru</v8:lang>\n\t\t\t\t\t<v8:content>Присоединённые файлы документа</v8:content>\n\t\t\t\t</v8:item>\n\t\t\t</ToolTip>\n'
            + '\t\t\t<Action>Файлы</Action>\n\t\t</Command>\n\t</Commands>\n')
    f = f.replace('\t</Attributes>\n', '\t</Attributes>\n' + cmds, 1)
    write(root, FD + '/Ext/Form.xml', f, bom=True)
    m = rd(FD + '/Ext/Form/Module.bsl').replace('\r\n', '\n')
    m = m.replace('\tЕсли Объект.Ссылка.Пустая() Тогда\n\t\tЕсли Не ЗначениеЗаполнено(Объект.ДатаПроведенияРабот)',
                  '\t// СтандартныеПодсистемы.ПодключаемыеКоманды\n'
                  '\tМодульПодключаемыеКоманды = ОбщегоНазначения.ОбщийМодуль("ПодключаемыеКоманды");\n'
                  '\tМодульПодключаемыеКоманды.ПриСозданииНаСервере(ЭтотОбъект);\n'
                  '\t// Конец СтандартныеПодсистемы.ПодключаемыеКоманды\n\t\n'
                  '\tЕсли Объект.Ссылка.Пустая() Тогда\n\t\tЕсли Не ЗначениеЗаполнено(Объект.ДатаПроведенияРабот)', 1)
    m = m.rstrip()
    assert m.endswith('#КонецОбласти')
    m = m[:-len('#КонецОбласти')] + bsl('Obsluzhivanie.podkl.bsl').replace('\r\n', '\n')
    write_bsl(root, FD + '/Ext/Form/Module.bsl', m)

# ---------- 4. форма списка документа с подключаемыми командами ----------
FL = 'ФормаСписка'
ids = Ids(1)
body = ('\t<AutoCommandBar name="ФормаКоманднаяПанель" id="-1">\n\t\t<Autofill>true</Autofill>\n\t</AutoCommandBar>\n'
        '\t<Events>\n\t\t<Event name="OnCreateAtServer">ПриСозданииНаСервере</Event>\n\t</Events>\n\t<ChildItems>\n')
t, cm, ab, tt = ids(), ids(), ids(), ids()
body += (f'\t\t<Table name="Список" id="{t}">\n\t\t\t<Representation>List</Representation>\n\t\t\t<CommandBarLocation>None</CommandBarLocation>\n\t\t\t<DefaultItem>true</DefaultItem>\n\t\t\t<DataPath>Список</DataPath>\n'
         f'\t\t\t<ContextMenu name="СписокКонтекстноеМеню" id="{cm}"/>\n\t\t\t<AutoCommandBar name="СписокКоманднаяПанель" id="{ab}"/>\n'
         f'\t\t\t<ExtendedTooltip name="СписокРасширеннаяПодсказка" id="{tt}"/>\n'
         '\t\t\t<Events>\n\t\t\t\t<Event name="OnActivateRow">СписокПриАктивизацииСтроки</Event>\n\t\t\t</Events>\n\t\t\t<ChildItems>\n')
for name, path in (('Дата', 'Список.Date'), ('Номер', 'Список.Number'), ('Клиент', 'Список.Клиент'), ('Договор', 'Список.Договор'),
                   ('Специалист', 'Список.Специалист'), ('ДатаПроведенияРабот', 'Список.ДатаПроведенияРабот')):
    a, b, c = ids(), ids(), ids()
    body += (f'\t\t\t\t<LabelField name="Список{name}" id="{a}">\n\t\t\t\t\t<DataPath>{path}</DataPath>\n'
             f'\t\t\t\t\t<ContextMenu name="Список{name}КонтекстноеМеню" id="{b}"/>\n\t\t\t\t\t<ExtendedTooltip name="Список{name}РасширеннаяПодсказка" id="{c}"/>\n\t\t\t\t</LabelField>\n')
body += '\t\t\t</ChildItems>\n\t\t</Table>\n'
body += ('\t</ChildItems>\n\t<Attributes>\n\t\t<Attribute name="Список" id="1000">\n\t\t\t<Type>\n\t\t\t\t<v8:Type>cfg:DynamicList</v8:Type>\n\t\t\t</Type>\n'
         '\t\t\t<MainAttribute>true</MainAttribute>\n\t\t\t<Settings xsi:type="DynamicList">\n\t\t\t\t<ManualQuery>false</ManualQuery>\n'
         f'\t\t\t\t<DynamicDataRead>true</DynamicDataRead>\n\t\t\t\t<MainTable>Document.{DOC}</MainTable>\n\t\t\t</Settings>\n\t\t</Attribute>\n\t</Attributes>\n')
write(root, f'Documents/{DOC}/Forms/{FL}.xml', form_descriptor(FL, 'Форма списка'), bom=True)
write(root, f'Documents/{DOC}/Forms/{FL}/Ext/Form.xml', form_xml(body), bom=True)
write_bsl(root, f'Documents/{DOC}/Forms/{FL}/Ext/Form/Module.bsl', bsl('Obsluzhivanie.list.bsl'))
rel = f'Documents/{DOC}.xml'
s = rd(rel)
if f'<Form>{FL}</Form>' not in s:
    s = s.replace('<DefaultListForm/>', f'<DefaultListForm>Document.{DOC}.Form.{FL}</DefaultListForm>', 1)
    nl = '\r\n' if '\r\n' in s else '\n'
    pos = s.rfind('</ChildObjects>')
    pos = s.rfind('\n', 0, pos) + 1
    s = s[:pos] + f'\t\t\t<Form>{FL}</Form>{nl}' + s[pos:]
    wr(rel, s)
print('stage10 ok')
