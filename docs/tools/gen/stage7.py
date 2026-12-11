# -*- coding: utf-8 -*-
"""Этап 7: формы документов ВКМ_ОбслуживаниеКлиента, ВКМ_НачислениеЗарплаты, ВКМ_НачислениеФиксированныхПремий, ВКМ_ВыплатаЗарплаты.
Запускать ПОСЛЕ stage3 (он перезаписывает зарплатные документы)."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import vkm
from vkm import *

vkm._N[0] = 700000
root = sys.argv[1]
B = os.path.join(os.path.dirname(__file__), 'bsl')
def bsl(n): return open(os.path.join(B, n), encoding='utf-8').read()
def rd(rel): return open(os.path.join(root, rel), encoding='utf-8-sig', newline='').read()
def wr(rel, s): open(os.path.join(root, rel), 'w', encoding='utf-8-sig', newline='').write(s)

FN = 'ФормаДокумента'


def make_form(doc, header, ts_name, columns, module=None):
    """header: [(имя, путь, extra)]; columns: [(имя, readonly, extra)]."""
    ids = Ids(1)
    body = '\t<AutoCommandBar name="ФормаКоманднаяПанель" id="-1">\n\t\t<Autofill>true</Autofill>\n\t</AutoCommandBar>\n'
    body += '\t<Events>\n\t\t<Event name="OnCreateAtServer">ПриСозданииНаСервере</Event>\n\t</Events>\n\t<ChildItems>\n' if module else ''
    if not module:
        body += '\t<ChildItems>\n'
    body += input_field(ids, 'Номер', 'Объект.Number', 2) + input_field(ids, 'Дата', 'Объект.Date', 2)
    for name, path, extra in header:
        body += input_field(ids, name, path, 2, extra=extra)
    t, cm, ab, tt = ids(), ids(), ids(), ids()
    body += (f'\t\t<Table name="{ts_name}" id="{t}">\n\t\t\t<DataPath>Объект.{ts_name}</DataPath>\n'
             f'\t\t\t<ContextMenu name="{ts_name}КонтекстноеМеню" id="{cm}"/>\n\t\t\t<AutoCommandBar name="{ts_name}КоманднаяПанель" id="{ab}"/>\n'
             f'\t\t\t<ExtendedTooltip name="{ts_name}РасширеннаяПодсказка" id="{tt}"/>\n\t\t\t<ChildItems>\n')
    for name, ro, extra in columns:
        body += input_field(ids, f'{ts_name}{name}', f'Объект.{ts_name}.{name}', 4, extra=extra, readonly=ro)
    body += '\t\t\t</ChildItems>\n\t\t</Table>\n'
    body += ('\t</ChildItems>\n\t<Attributes>\n\t\t<Attribute name="Объект" id="1000">\n\t\t\t<Type>\n'
             f'\t\t\t\t<v8:Type>cfg:DocumentObject.{doc}</v8:Type>\n\t\t\t</Type>\n'
             '\t\t\t<MainAttribute>true</MainAttribute>\n\t\t\t<SavedData>true</SavedData>\n\t\t</Attribute>\n\t</Attributes>\n')
    write(root, f'Documents/{doc}/Forms/{FN}.xml', form_descriptor(FN, 'Форма документа'), bom=True)
    write(root, f'Documents/{doc}/Forms/{FN}/Ext/Form.xml', form_xml(body), bom=True)
    if module:
        write_bsl(root, f'Documents/{doc}/Forms/{FN}/Ext/Form/Module.bsl', bsl(module))
    rel = f'Documents/{doc}.xml'
    s = rd(rel)
    if f'<Form>{FN}</Form>' not in s:
        s = s.replace('<DefaultObjectForm/>', f'<DefaultObjectForm>Document.{doc}.Form.{FN}</DefaultObjectForm>', 1)
        nl = '\r\n' if '\r\n' in s else '\n'
        pos = s.rfind('</ChildObjects>')
        pos = s.rfind('\n', 0, pos) + 1
        s = s[:pos] + f'\t\t\t<Form>{FN}</Form>{nl}' + s[pos:]
        wr(rel, s)


LINK = ('\t\t\t<ChoiceParameterLinks>\n\t\t\t\t<xr:Link>\n\t\t\t\t\t<xr:Name>Отбор.Владелец</xr:Name>\n\t\t\t\t\t<xr:DataPath xsi:type="xs:string">Объект.Клиент</xr:DataPath>\n'
        '\t\t\t\t\t<xr:ValueChange>Clear</xr:ValueChange>\n\t\t\t\t</xr:Link>\n\t\t\t</ChoiceParameterLinks>\n')
ONCH = '\t\t\t<Events>\n\t\t\t\t<Event name="OnChange">ВыполненныеРаботыФактическиПотраченоЧасовПриИзменении</Event>\n\t\t\t</Events>\n'

make_form('ВКМ_ОбслуживаниеКлиента',
          [('Клиент', 'Объект.Клиент', ''), ('Договор', 'Объект.Договор', LINK), ('Специалист', 'Объект.Специалист', ''),
           ('ДатаПроведенияРабот', 'Объект.ДатаПроведенияРабот', ''), ('ВремяНачалаПлан', 'Объект.ВремяНачалаПлан', ''),
           ('ВремяОкончанияПлан', 'Объект.ВремяОкончанияПлан', ''), ('ОписаниеПроблемы', 'Объект.ОписаниеПроблемы', ''),
           ('Комментарий', 'Объект.Комментарий', '')],
          'ВыполненныеРаботы',
          [('ОписаниеРабот', False, ''), ('ФактическиПотраченоЧасов', False, ONCH), ('ЧасыКОплатеКлиенту', False, '')],
          module='Obsluzhivanie.form.bsl')
make_form('ВКМ_НачислениеЗарплаты', [('ПериодРегистрации', 'Объект.ПериодРегистрации', '')], 'Сотрудники', [('Сотрудник', False, '')])
make_form('ВКМ_НачислениеФиксированныхПремий', [('ПериодРегистрации', 'Объект.ПериодРегистрации', '')], 'СписокСотрудников',
          [('Сотрудник', False, ''), ('СуммаПремии', False, '')])
make_form('ВКМ_ВыплатаЗарплаты', [], 'Выплаты', [('Сотрудник', False, ''), ('Сумма', False, '')])
print('stage7 ok')
