# -*- coding: utf-8 -*-
"""Этап 3а: регистры зарплаты, планы видов расчёта, регистры расчёта."""
import sys, os, re
sys.path.insert(0, os.path.dirname(__file__))
import vkm
from vkm import *

vkm._N[0] = 200000
root = sys.argv[1]
EMP = T_ref('Catalog', 'Пользователи')

# 1. Регистр сведений: условия оплаты
write(root, 'InformationRegisters/ВКМ_УсловияОплатыСотрудников.xml',
      info_register('ВКМ_УсловияОплатыСотрудников', 'Условия оплаты сотрудников', 'Month',
                    dims=[('Сотрудник', 'Сотрудник', EMP)],
                    ress=[('Оклад', 'Оклад', T_num(15, 2)), ('ПроцентОтРабот', 'Процент от работ', T_num(5, 2))]), bom=True)
register_in_config(root, 'InformationRegister', 'ВКМ_УсловияОплатыСотрудников')

# 2. Регистры накопления
write(root, 'AccumulationRegisters/ВКМ_ВыполненныеСотрудникомРаботы.xml',
      acc_register('ВКМ_ВыполненныеСотрудникомРаботы', 'Выполненные сотрудником работы',
                   dims=[('Сотрудник', 'Сотрудник', EMP)],
                   ress=[('ЧасовКОплате', 'Часов к оплате', T_num(15, 2)), ('СуммаКОплате', 'Сумма к оплате', T_num(15, 2))],
                   reg_type='Turnovers'), bom=True)
register_in_config(root, 'AccumulationRegister', 'ВКМ_ВыполненныеСотрудникомРаботы')

write(root, 'AccumulationRegisters/ВКМ_ВзаиморасчетыССотрудниками.xml',
      acc_register('ВКМ_ВзаиморасчетыССотрудниками', 'Взаиморасчеты с сотрудниками',
                   dims=[('Сотрудник', 'Сотрудник', EMP)],
                   ress=[('Сумма', 'Сумма', T_num(15, 2))],
                   reg_type='Balance'), bom=True)
register_in_config(root, 'AccumulationRegister', 'ВКМ_ВзаиморасчетыССотрудниками')

# 3. Планы видов расчёта (клоны из ЗУП) и регистры расчёта
charts = [
    # имя, синоним, предопределённые, зависимость/база
    ('ВКМ_ОсновныеНачисления', 'Основные начисления',
     [('Оклад', '00001', 'Оклад'), ('ПроцентОтРабот', '00002', 'Процент от работ'), ('Отпуск', '00003', 'Отпускные')], 'DontUse', []),
    ('ВКМ_ДополнительныеНачисления', 'Дополнительные начисления', [('Премия', '00001', 'Премия')], 'DontUse', []),
    ('ВКМ_Удержания', 'Удержания', [('НДФЛ', '00001', 'НДФЛ')], 'OnActionPeriod',
     ['ChartOfCalculationTypes.ВКМ_ОсновныеНачисления', 'ChartOfCalculationTypes.ВКМ_ДополнительныеНачисления']),
]
for name, title, items, dep, bases in charts:
    base_xml = ''.join(f'\t\t\t\t<xr:Item xsi:type="xr:MDObjectRef">{b}</xr:Item>\n' for b in bases)
    subs = [(r'<DependenceOnCalculationTypes>\w+</DependenceOnCalculationTypes>', f'<DependenceOnCalculationTypes>{dep}</DependenceOnCalculationTypes>'),
            (r'<BaseCalculationTypes>.*?</BaseCalculationTypes>', ('<BaseCalculationTypes>\n' + base_xml + '\t\t\t</BaseCalculationTypes>') if bases else '<BaseCalculationTypes/>')]
    txt = clone_template('ChartsOfCalculationTypes/Удержания.xml', 'Удержания', name, 'Удержания', title, '', subs)
    write(root, f'ChartsOfCalculationTypes/{name}.xml', txt, bom=True)
    write(root, f'ChartsOfCalculationTypes/{name}/Ext/Predefined.xml', predefined_calc(items), bom=True)
    register_in_config(root, 'ChartOfCalculationTypes', name)

    action = 'false'  # период действия не используем: сроки отпуска считаются в коде документа
    base_p = 'true' if name == 'ВКМ_Удержания' else 'false'
    subs = [(r'<ActionPeriod>\w+</ActionPeriod>', f'<ActionPeriod>{action}</ActionPeriod>'),
            (r'<BasePeriod>\w+</BasePeriod>', f'<BasePeriod>{base_p}</BasePeriod>'),
            (r'<ChartOfCalculationTypes>[^<]*</ChartOfCalculationTypes>', f'<ChartOfCalculationTypes>ChartOfCalculationTypes.{name}</ChartOfCalculationTypes>')]
    txt = clone_template('CalculationRegisters/Удержания.xml', 'Удержания', name, 'Удержания', title,
                         calc_children('Сотрудник', 'Сотрудник', EMP), subs)
    write(root, f'CalculationRegisters/{name}.xml', txt, bom=True)
    register_in_config(root, 'CalculationRegister', name)

# 4. Подсистемы
for sub in ('ВКМ_ДобавленныеОбъекты',):
    rel = f'Subsystems/{sub}.xml'
    s = open(os.path.join(root, rel), encoding='utf-8-sig', newline='').read()
    nl = '\r\n' if '\r\n' in s else '\n'
    add = ['InformationRegister.ВКМ_УсловияОплатыСотрудников', 'AccumulationRegister.ВКМ_ВыполненныеСотрудникомРаботы',
           'AccumulationRegister.ВКМ_ВзаиморасчетыССотрудниками', 'ChartOfCalculationTypes.ВКМ_ОсновныеНачисления',
           'ChartOfCalculationTypes.ВКМ_ДополнительныеНачисления', 'ChartOfCalculationTypes.ВКМ_Удержания',
           'CalculationRegister.ВКМ_ОсновныеНачисления', 'CalculationRegister.ВКМ_ДополнительныеНачисления', 'CalculationRegister.ВКМ_Удержания']
    for a in add:
        if a not in s:
            s = s.replace('\t\t\t</Content>', f'\t\t\t\t<xr:Item xsi:type="xr:MDObjectRef">{a}</xr:Item>{nl}\t\t\t</Content>', 1)
    open(os.path.join(root, rel), 'w', encoding='utf-8-sig', newline='').write(s)


# 5. Общий модуль расчёта
B = os.path.join(os.path.dirname(__file__), 'bsl')
bsl = lambda n: open(os.path.join(B, n), encoding='utf-8').read()
write(root, 'CommonModules/ВКМ_РасчетЗарплаты.xml', common_module('ВКМ_РасчетЗарплаты', 'Расчет зарплаты (ВКМ)', server=True), bom=True)
register_in_config(root, 'CommonModule', 'ВКМ_РасчетЗарплаты')
write_bsl(root, 'CommonModules/ВКМ_РасчетЗарплаты/Ext/Module.bsl', bsl('ВКМ_РасчетЗарплаты.bsl'))

# 6. Документы
A = lambda n, t, ty, fc='DontCheck': attr_xml('Attribute', n, t, ty, 3, 'attr', fc)
TA = lambda n, t, ty, fc='DontCheck': attr_xml('Attribute', n, t, ty, 5, 'attr', fc)
EMPR = T_ref('Catalog', 'Пользователи')


def make_doc(name, title, list_title, attrs, ts, regs, module):
    write(root, f'Documents/{name}.xml', document(name, title, list_title, attrs, ts, registers=regs), bom=True)
    register_in_config(root, 'Document', name)
    write_bsl(root, f'Documents/{name}/Ext/ObjectModule.bsl', bsl(module))


make_doc('ВКМ_НачислениеЗарплаты', 'Начисление зарплаты', 'Начисления зарплаты',
         A('ПериодРегистрации', 'Период регистрации (месяц)', T_date(), 'ShowError'),
         tabular('Document', 'ВКМ_НачислениеЗарплаты', 'Сотрудники', 'Сотрудники', TA('Сотрудник', 'Сотрудник', EMPR, 'ShowError')),
         ['CalculationRegister.ВКМ_ОсновныеНачисления', 'CalculationRegister.ВКМ_Удержания', 'AccumulationRegister.ВКМ_ВзаиморасчетыССотрудниками'],
         'НачислениеЗарплаты.ObjectModule.bsl')
make_doc('ВКМ_НачислениеФиксированныхПремий', 'Начисление фиксированных премий', 'Начисления фиксированных премий',
         A('ПериодРегистрации', 'Период регистрации (месяц)', T_date(), 'ShowError'),
         tabular('Document', 'ВКМ_НачислениеФиксированныхПремий', 'СписокСотрудников', 'Список сотрудников',
                 TA('Сотрудник', 'Сотрудник', EMPR, 'ShowError') + TA('СуммаПремии', 'Сумма премии', T_num(15, 2, True), 'ShowError')),
         ['CalculationRegister.ВКМ_ДополнительныеНачисления', 'CalculationRegister.ВКМ_Удержания', 'AccumulationRegister.ВКМ_ВзаиморасчетыССотрудниками'],
         'НачислениеФиксированныхПремий.ObjectModule.bsl')
make_doc('ВКМ_ВыплатаЗарплаты', 'Выплата зарплаты', 'Выплаты зарплаты', '',
         tabular('Document', 'ВКМ_ВыплатаЗарплаты', 'Выплаты', 'Выплаты',
                 TA('Сотрудник', 'Сотрудник', EMPR, 'ShowError') + TA('Сумма', 'Сумма', T_num(15, 2, True), 'ShowError')),
         ['AccumulationRegister.ВКМ_ВзаиморасчетыССотрудниками'], 'ВыплатаЗарплаты.ObjectModule.bsl')
write(root, 'Documents/ВКМ_ГрафикОтпусков.xml',
      document('ВКМ_ГрафикОтпусков', 'График отпусков', 'Графики отпусков', A('Год', 'Год', T_num(4, 0, True), 'ShowError'),
               tabular('Document', 'ВКМ_ГрафикОтпусков', 'ОтпускаСотрудников', 'Отпуска сотрудников',
                       TA('Сотрудник', 'Сотрудник', EMPR, 'ShowError') + TA('ДатаНачала', 'Дата начала', T_date(), 'ShowError')
                       + TA('ДатаОкончания', 'Дата окончания', T_date(), 'ShowError')
                       + TA('ВсегоДнейСотрудника', 'Всего календарных дней сотрудника', T_num(5, 0, True))), registers=[]), bom=True)
register_in_config(root, 'Document', 'ВКМ_ГрафикОтпусков')

# 7. Подсистема
rel = 'Subsystems/ВКМ_ДобавленныеОбъекты.xml'
s = open(os.path.join(root, rel), encoding='utf-8-sig', newline='').read()
s = open(os.path.join(root, rel), encoding='utf-8-sig', newline='').read()
nl = '\r\n' if '\r\n' in s else '\n'
for a in ['CommonModule.ВКМ_РасчетЗарплаты', 'Document.ВКМ_НачислениеЗарплаты', 'Document.ВКМ_НачислениеФиксированныхПремий',
          'Document.ВКМ_ВыплатаЗарплаты', 'Document.ВКМ_ГрафикОтпусков']:
    if a not in s:
        s = s.replace('\t\t\t</Content>', f'\t\t\t\t<xr:Item xsi:type="xr:MDObjectRef">{a}</xr:Item>{nl}\t\t\t</Content>', 1)
open(os.path.join(root, rel), 'w', encoding='utf-8-sig', newline='').write(s)
print('stage3 ok')

# 8. Демоданные (модуль доступен по внешнему соединению для тестов и наполнения)
write(root, 'CommonModules/ВКМ_ЗаполнениеДемоданных.xml',
      common_module('ВКМ_ЗаполнениеДемоданных', 'Заполнение демоданных (ВКМ)', server=True), bom=True)
s = open(os.path.join(root, 'CommonModules/ВКМ_ЗаполнениеДемоданных.xml'), encoding='utf-8-sig', newline='').read()
s = s.replace('<ExternalConnection>false</ExternalConnection>', '<ExternalConnection>true</ExternalConnection>').replace('<Privileged>false</Privileged>', '<Privileged>true</Privileged>')
open(os.path.join(root, 'CommonModules/ВКМ_ЗаполнениеДемоданных.xml'), 'w', encoding='utf-8-sig', newline='').write(s)
register_in_config(root, 'CommonModule', 'ВКМ_ЗаполнениеДемоданных')
write_bsl(root, 'CommonModules/ВКМ_ЗаполнениеДемоданных/Ext/Module.bsl', bsl('ВКМ_ЗаполнениеДемоданных.bsl'))
print('stage3 demo ok')

# 9. Проверка демоданных (машинная сводка для автотеста)
write(root, 'CommonModules/ВКМ_ПроверкаДемоданных.xml', common_module('ВКМ_ПроверкаДемоданных', 'Проверка демоданных (ВКМ)', server=True), bom=True)
s = open(os.path.join(root, 'CommonModules/ВКМ_ПроверкаДемоданных.xml'), encoding='utf-8-sig', newline='').read()
s = s.replace('<ExternalConnection>false</ExternalConnection>', '<ExternalConnection>true</ExternalConnection>').replace('<Privileged>false</Privileged>', '<Privileged>true</Privileged>')
open(os.path.join(root, 'CommonModules/ВКМ_ПроверкаДемоданных.xml'), 'w', encoding='utf-8-sig', newline='').write(s)
register_in_config(root, 'CommonModule', 'ВКМ_ПроверкаДемоданных')
write_bsl(root, 'CommonModules/ВКМ_ПроверкаДемоданных/Ext/Module.bsl', bsl('ВКМ_ПроверкаДемоданных.bsl'))
print('stage3 check ok')
