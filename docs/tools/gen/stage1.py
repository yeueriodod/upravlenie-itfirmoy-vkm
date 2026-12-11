# -*- coding: utf-8 -*-
"""Этап 1: заявки клиентов (метаданные и модули). Идемпотентен: перезаписывает свои файлы."""
import sys, os, re
sys.path.insert(0, os.path.dirname(__file__))
from vkm import *

root = sys.argv[1]

# 1. Значение перечисления
p = os.path.join(root, 'Enums', 'ВидыДоговоровКонтрагентов.xml')
s = open(p, encoding='utf-8-sig', newline='').read()
if 'ВКМ_АбонентскоеОбслуживание' not in s:
    nl = '\r\n' if '\r\n' in s else '\n'
    val = (f'\t\t\t<EnumValue uuid="{U()}">\n\t\t\t\t<Properties>\n\t\t\t\t\t<Name>ВКМ_АбонентскоеОбслуживание</Name>\n'
           + syn('Абонентское обслуживание', 5) + '\t\t\t\t\t<Comment/>\n\t\t\t\t</Properties>\n\t\t\t</EnumValue>\n').replace('\n', nl)
    i = s.rfind('</ChildObjects>')
    i = s.rfind('\n', 0, i) + 1
    s = s[:i] + val + s[i:]
    open(p, 'w', encoding='utf-8-sig', newline='').write(s)

# 2. Реквизиты договора
p = os.path.join(root, 'Catalogs', 'ДоговорыКонтрагентов.xml')
s = open(p, encoding='utf-8-sig', newline='').read()
if 'ВКМ_ДатаНачала' not in s:
    nl = '\r\n' if '\r\n' in s else '\n'
    add = (attr_xml('Attribute', 'ВКМ_ДатаНачала', 'Дата начала', T_date(), 3, 'catalog')
           + attr_xml('Attribute', 'ВКМ_ДатаОкончания', 'Дата окончания', T_date(), 3, 'catalog')
           + attr_xml('Attribute', 'ВКМ_АбонентскаяПлата', 'Абонентская плата (в месяц)', T_num(15, 2, True), 3, 'catalog')
           + attr_xml('Attribute', 'ВКМ_СтоимостьЧаса', 'Стоимость часа работы специалиста', T_num(15, 2, True), 3, 'catalog')).replace('\n', nl)
    # перед первым <TabularSection или </ChildObjects>; реквизиты кладём после последнего Attribute
    last = [m for m in re.finditer(r'\t\t\t</Attribute>\r?\n', s)][-1]
    s = s[:last.end()] + add + s[last.end():]
    open(p, 'w', encoding='utf-8-sig', newline='').write(s)

# 3. Константы
for name, title, t in [
    ('ВКМ_ТокенТелеграмБота', 'Токен телеграм-бота', T_str(100)),
    ('ВКМ_ИдентификаторГруппыТелеграм', 'Идентификатор группы телеграм', T_str(50)),
    ('ВКМ_НоменклатураАбонентскаяПлата', 'Номенклатура: абонентская плата', T_ref('Catalog', 'Номенклатура')),
    ('ВКМ_НоменклатураРаботыСпециалиста', 'Номенклатура: работы специалиста', T_ref('Catalog', 'Номенклатура')),
]:
    write(root, f'Constants/{name}.xml', constant(name, title, t), bom=True)
    register_in_config(root, 'Constant', name)

# 4. Справочник очереди уведомлений
cat = catalog('ВКМ_УведомленияТелеграмБоту', 'Уведомления телеграм-боту', 'Уведомление телеграм-боту',
              attrs_xml=attr_xml('Attribute', 'ТекстСообщения', 'Текст сообщения', T_str(0), 3, 'catalog', extra='unlimited'),
              code_len=0, desc_len=0, autonum=False)
write(root, 'Catalogs/ВКМ_УведомленияТелеграмБоту.xml', cat, bom=True)
register_in_config(root, 'Catalog', 'ВКМ_УведомленияТелеграмБоту')

# 5. Общий модуль ВКМ_Телеграм
write(root, 'CommonModules/ВКМ_Телеграм.xml', common_module('ВКМ_Телеграм', 'Телеграм (ВКМ)', server=True), bom=True)
register_in_config(root, 'CommonModule', 'ВКМ_Телеграм')
write_bsl(root, 'CommonModules/ВКМ_Телеграм/Ext/Module.bsl', open(os.path.join(os.path.dirname(__file__), 'bsl', 'ВКМ_Телеграм.bsl'), encoding='utf-8').read())

# 6. Регламентное задание
write(root, 'ScheduledJobs/ВКМ_ОтправкаУведомленийТелеграм.xml',
      scheduled_job('ВКМ_ОтправкаУведомленийТелеграм', 'Отправка уведомлений телеграм',
                    'CommonModule.ВКМ_Телеграм.ОтправитьУведомленияИзОчереди', key=U()), bom=True)
register_in_config(root, 'ScheduledJob', 'ВКМ_ОтправкаУведомленийТелеграм')

# 7. Регистр накопления
reg = acc_register('ВКМ_ВыполненныеКлиентуРаботы', 'Выполненные клиенту работы',
                   dims=[('Клиент', 'Клиент', T_ref('Catalog', 'Контрагенты')), ('Договор', 'Договор', T_ref('Catalog', 'ДоговорыКонтрагентов'))],
                   ress=[('КоличествоЧасов', 'Количество часов', T_num(15, 2)), ('СуммаКОплате', 'Сумма к оплате', T_num(15, 2))],
                   reg_type='Turnovers')
write(root, 'AccumulationRegisters/ВКМ_ВыполненныеКлиентуРаботы.xml', reg, bom=True)
register_in_config(root, 'AccumulationRegister', 'ВКМ_ВыполненныеКлиентуРаботы')

# 8. Документ
A = lambda n, t, ty, fc='DontCheck': attr_xml('Attribute', n, t, ty, 3, 'attr', fc)
attrs = (A('Клиент', 'Клиент', T_ref('Catalog', 'Контрагенты'), 'ShowError')
         + A('Договор', 'Договор', T_ref('Catalog', 'ДоговорыКонтрагентов'), 'ShowError')
         + A('Специалист', 'Специалист', T_ref('Catalog', 'Пользователи'), 'ShowError')
         + A('ДатаПроведенияРабот', 'Дата проведения работ', T_date(), 'ShowError')
         + A('ВремяНачалаПлан', 'Время начала (план)', T_date('Time'), 'ShowError')
         + A('ВремяОкончанияПлан', 'Время окончания (план)', T_date('Time'), 'ShowError')
         + attr_xml('Attribute', 'ОписаниеПроблемы', 'Описание проблемы', T_str(0), 3, 'attr', extra='unlimited')
         + attr_xml('Attribute', 'Комментарий', 'Комментарий', T_str(0), 3, 'attr', extra='unlimited'))
TA = lambda n, t, ty: attr_xml('Attribute', n, t, ty, 5, 'attr')
ts = tabular('Document', 'ВКМ_ОбслуживаниеКлиента', 'ВыполненныеРаботы', 'Выполненные работы',
             TA('ОписаниеРабот', 'Описание работ', T_str(0)).replace('<MultiLine>false', '<MultiLine>true')
             + TA('ФактическиПотраченоЧасов', 'Фактически потрачено часов', T_num(10, 2, True))
             + TA('ЧасыКОплатеКлиенту', 'Часы к оплате клиенту', T_num(10, 2, True)))
doc = document('ВКМ_ОбслуживаниеКлиента', 'Обслуживание клиента', 'Обслуживание клиентов', attrs, ts,
               registers=['AccumulationRegister.ВКМ_ВыполненныеКлиентуРаботы', 'AccumulationRegister.ВКМ_ВыполненныеСотрудникомРаботы'])
write(root, 'Documents/ВКМ_ОбслуживаниеКлиента.xml', doc, bom=True)
register_in_config(root, 'Document', 'ВКМ_ОбслуживаниеКлиента')
write_bsl(root, 'Documents/ВКМ_ОбслуживаниеКлиента/Ext/ObjectModule.bsl',
          open(os.path.join(os.path.dirname(__file__), 'bsl', 'ВКМ_ОбслуживаниеКлиента.ObjectModule.bsl'), encoding='utf-8').read())

print('stage1 ok')

# 9. Подсистемы
CONTENT_SERVICE = ['Document.ВКМ_ОбслуживаниеКлиента', 'AccumulationRegister.ВКМ_ВыполненныеКлиентуРаботы',
                   'Catalog.ВКМ_УведомленияТелеграмБоту']
write(root, 'Subsystems/ВКМ_ОбслуживаниеКлиентов.xml', subsystem('ВКМ_ОбслуживаниеКлиентов', 'Обслуживание клиентов', CONTENT_SERVICE), bom=True)
register_in_config(root, 'Subsystem', 'ВКМ_ОбслуживаниеКлиентов')
CONTENT_ALL = CONTENT_SERVICE + ['Constant.ВКМ_ТокенТелеграмБота', 'Constant.ВКМ_ИдентификаторГруппыТелеграм',
                                  'Constant.ВКМ_НоменклатураАбонентскаяПлата', 'Constant.ВКМ_НоменклатураРаботыСпециалиста',
                                  'CommonModule.ВКМ_Телеграм', 'ScheduledJob.ВКМ_ОтправкаУведомленийТелеграм']
write(root, 'Subsystems/ВКМ_ДобавленныеОбъекты.xml', subsystem('ВКМ_ДобавленныеОбъекты', 'Добавленные объекты', CONTENT_ALL), bom=True)
register_in_config(root, 'Subsystem', 'ВКМ_ДобавленныеОбъекты')
print('subsystems ok')
