# -*- coding: utf-8 -*-
"""Этап 6: форма графика отпусков с подсветкой сотрудников с отпуском более 28 календарных дней."""
import sys, os, re
sys.path.insert(0, os.path.dirname(__file__))
import vkm
from vkm import *

vkm._N[0] = 600000
root = sys.argv[1]
B = os.path.join(os.path.dirname(__file__), 'bsl')
def bsl(n): return open(os.path.join(B, n), encoding='utf-8').read()
def rd(rel): return open(os.path.join(root, rel), encoding='utf-8-sig', newline='').read()
def wr(rel, s): open(os.path.join(root, rel), 'w', encoding='utf-8-sig', newline='').write(s)

D = 'ВКМ_ГрафикОтпусков'
FN = 'ФормаДокумента'
write_bsl(root, f'Documents/{D}/Ext/ObjectModule.bsl', bsl('GrafikOtpuskov.ObjectModule.bsl'))

ids = Ids(1)
body = ('\t<ConditionalAppearance>\n\t\t<dcsset:item>\n\t\t\t<dcsset:selection>\n\t\t\t\t<dcsset:item>\n\t\t\t\t\t<dcsset:field>ОтпускаСотрудников</dcsset:field>\n\t\t\t\t</dcsset:item>\n\t\t\t</dcsset:selection>\n'
        '\t\t\t<dcsset:filter>\n\t\t\t\t<dcsset:item xsi:type="dcsset:FilterItemComparison">\n'
        '\t\t\t\t\t<dcsset:left xsi:type="dcscor:Field">Объект.ОтпускаСотрудников.ВсегоДнейСотрудника</dcsset:left>\n'
        '\t\t\t\t\t<dcsset:comparisonType>Greater</dcsset:comparisonType>\n\t\t\t\t\t<dcsset:right xsi:type="xs:decimal">28</dcsset:right>\n\t\t\t\t</dcsset:item>\n\t\t\t</dcsset:filter>\n'
        '\t\t\t<dcsset:appearance>\n\t\t\t\t<dcscor:item xsi:type="dcsset:SettingsParameterValue">\n\t\t\t\t\t<dcscor:parameter>BackColor</dcscor:parameter>\n'
        '\t\t\t\t\t<dcscor:value xsi:type="v8ui:Color">#FFC8C8</dcscor:value>\n\t\t\t\t</dcscor:item>\n\t\t\t</dcsset:appearance>\n\t\t</dcsset:item>\n\t</ConditionalAppearance>\n')
body += ('\t<AutoCommandBar name="ФормаКоманднаяПанель" id="-1">\n\t\t<Autofill>true</Autofill>\n\t\t<ChildItems>\n'
         + ''.join('\t' + l + '\n' for l in button(ids, 'АнализГрафика', 'АнализГрафика', 3).rstrip('\n').split('\n'))
         + '\t\t</ChildItems>\n\t</AutoCommandBar>\n')
body += ('\t<Events>\n\t\t<Event name="OnCreateAtServer">ПриСозданииНаСервере</Event>\n\t\t<Event name="OnReadAtServer">ПриЧтенииНаСервере</Event>\n\t</Events>\n\t<ChildItems>\n')
body += input_field(ids, 'Номер', 'Объект.Number', 2)
body += input_field(ids, 'Дата', 'Объект.Date', 2)
body += input_field(ids, 'Год', 'Объект.Год', 2)
t, cm, ab, tt = ids(), ids(), ids(), ids()
body += (f'\t\t<Table name="ОтпускаСотрудников" id="{t}">\n\t\t\t<DataPath>Объект.ОтпускаСотрудников</DataPath>\n'
         f'\t\t\t<ContextMenu name="ОтпускаСотрудниковКонтекстноеМеню" id="{cm}"/>\n\t\t\t<AutoCommandBar name="ОтпускаСотрудниковКоманднаяПанель" id="{ab}"/>\n'
         f'\t\t\t<ExtendedTooltip name="ОтпускаСотрудниковРасширеннаяПодсказка" id="{tt}"/>\n'
         '\t\t\t<Events>\n\t\t\t\t<Event name="OnEditEnd">ОтпускаСотрудниковПриОкончанииРедактирования</Event>\n\t\t\t\t<Event name="AfterDeleteRow">ОтпускаСотрудниковПослеУдаления</Event>\n\t\t\t</Events>\n'
         '\t\t\t<ChildItems>\n'
         + input_field(ids, 'ОтпускаСотрудниковСотрудник', 'Объект.ОтпускаСотрудников.Сотрудник', 4)
         + input_field(ids, 'ОтпускаСотрудниковДатаНачала', 'Объект.ОтпускаСотрудников.ДатаНачала', 4)
         + input_field(ids, 'ОтпускаСотрудниковДатаОкончания', 'Объект.ОтпускаСотрудников.ДатаОкончания', 4)
         + input_field(ids, 'ОтпускаСотрудниковВсегоДней', 'Объект.ОтпускаСотрудников.ВсегоДнейСотрудника', 4, readonly=True)
         + '\t\t\t</ChildItems>\n\t\t</Table>\n')
body += ('\t</ChildItems>\n\t<Attributes>\n\t\t<Attribute name="Объект" id="1000">\n\t\t\t<Type>\n\t\t\t\t<v8:Type>cfg:DocumentObject.ВКМ_ГрафикОтпусков</v8:Type>\n\t\t\t</Type>\n'
         '\t\t\t<MainAttribute>true</MainAttribute>\n\t\t\t<SavedData>true</SavedData>\n\t\t</Attribute>\n\t</Attributes>\n'
         '\t<Commands>\n\t\t<Command name="АнализГрафика" id="1001">\n' + title_xml('Анализ графика', 3)
         + '\t\t\t<ToolTip>\n\t\t\t\t<v8:item>\n\t\t\t\t\t<v8:lang>ru</v8:lang>\n\t\t\t\t\t<v8:content>Диаграмма Ганта по отпускам сотрудников документа</v8:content>\n\t\t\t\t</v8:item>\n\t\t\t</ToolTip>\n'
         + '\t\t\t<Action>АнализГрафика</Action>\n\t\t</Command>\n\t</Commands>\n')
write(root, f'Documents/{D}/Forms/{FN}.xml', form_descriptor(FN, 'Форма документа'), bom=True)
write(root, f'Documents/{D}/Forms/{FN}/Ext/Form.xml', form_xml(body), bom=True)
write_bsl(root, f'Documents/{D}/Forms/{FN}/Ext/Form/Module.bsl', bsl('GrafikOtpuskov.form.bsl'))

rel = f'Documents/{D}.xml'
s = rd(rel)
if f'<Form>{FN}</Form>' not in s:
    s = s.replace('<DefaultObjectForm/>', f'<DefaultObjectForm>Document.{D}.Form.{FN}</DefaultObjectForm>', 1)
    nl = '\r\n' if '\r\n' in s else '\n'
    pos = s.rfind('</ChildObjects>')
    pos = s.rfind('\n', 0, pos) + 1
    s = s[:pos] + f'\t\t\t<Form>{FN}</Form>{nl}' + s[pos:]
    wr(rel, s)

# ---- дополнительная форма документа АнализГрафика: диаграмма Ганта, данные приходят через временное хранилище ----
FA = 'АнализГрафика'
ids = Ids(1)
a, b, c = ids(), ids(), ids()
body = '\t<Title>\n\t\t<v8:item>\n\t\t\t<v8:lang>ru</v8:lang>\n\t\t\t<v8:content>Анализ графика отпусков</v8:content>\n\t\t</v8:item>\n\t</Title>\n'
body += '\t<AutoCommandBar name="ФормаКоманднаяПанель" id="-1">\n\t\t<Autofill>true</Autofill>\n\t</AutoCommandBar>\n'
body += '\t<Events>\n\t\t<Event name="OnCreateAtServer">ПриСозданииНаСервере</Event>\n\t</Events>\n\t<ChildItems>\n'
body += (f'\t\t<ChartField name="Диаграмма" id="{a}">\n\t\t\t<DataPath>Диаграмма</DataPath>\n'
         + title_xml('Диаграмма Ганта: отпуска сотрудников', 3)
         + f'\t\t\t<ContextMenu name="ДиаграммаКонтекстноеМеню" id="{b}"/>\n\t\t\t<ExtendedTooltip name="ДиаграммаРасширеннаяПодсказка" id="{c}"/>\n\t\t</ChartField>\n')
body += ('\t</ChildItems>\n\t<Attributes>\n\t\t<Attribute name="Объект" id="1000">\n\t\t\t<Type>\n\t\t\t\t<v8:Type>cfg:DocumentObject.ВКМ_ГрафикОтпусков</v8:Type>\n\t\t\t</Type>\n'
         '\t\t\t<MainAttribute>true</MainAttribute>\n\t\t</Attribute>\n'
         '\t\t<Attribute name="Диаграмма" id="1001">\n' + title_xml('Диаграмма', 3)
         + '\t\t\t<Type>\n\t\t\t\t<v8:Type xmlns:d5p1="http://v8.1c.ru/8.2/data/chart">d5p1:GanttChart</v8:Type>\n\t\t\t</Type>\n\t\t</Attribute>\n\t</Attributes>\n'
         '\t<Parameters>\n\t\t<Parameter name="АдресХранилища">\n\t\t\t<Type>\n\t\t\t\t<v8:Type>xs:string</v8:Type>\n\t\t\t\t<v8:StringQualifiers>\n\t\t\t\t\t<v8:Length>0</v8:Length>\n\t\t\t\t\t<v8:AllowedLength>Variable</v8:AllowedLength>\n\t\t\t\t</v8:StringQualifiers>\n\t\t\t</Type>\n\t\t</Parameter>\n\t</Parameters>\n')
write(root, f'Documents/{D}/Forms/{FA}.xml', form_descriptor(FA, 'Анализ графика'), bom=True)
write(root, f'Documents/{D}/Forms/{FA}/Ext/Form.xml', form_xml(body), bom=True)
write_bsl(root, f'Documents/{D}/Forms/{FA}/Ext/Form/Module.bsl', bsl('AnalizGrafika.form.bsl'))
s = rd(rel)
if f'<Form>{FA}</Form>' not in s:
    nl = '\r\n' if '\r\n' in s else '\n'
    pos = s.rfind('</ChildObjects>')
    pos = s.rfind('\n', 0, pos) + 1
    s = s[:pos] + f'\t\t\t<Form>{FA}</Form>{nl}' + s[pos:]
    wr(rel, s)
print('stage6 ok')
