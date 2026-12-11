# -*- coding: utf-8 -*-
"""Этап 9: модуль сценарных тестов ВКМ_ТестыДиплома (внешнее соединение, привилегированный)."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import vkm
from vkm import *

vkm._N[0] = 900000
root = sys.argv[1]
B = os.path.join(os.path.dirname(__file__), 'bsl')
n = 'ВКМ_ТестыДиплома'
write(root, f'CommonModules/{n}.xml', common_module(n, 'Тесты диплома (ВКМ)', server=True), bom=True)
p = os.path.join(root, f'CommonModules/{n}.xml')
s = open(p, encoding='utf-8-sig', newline='').read()
s = s.replace('<ExternalConnection>false</ExternalConnection>', '<ExternalConnection>true</ExternalConnection>').replace('<Privileged>false</Privileged>', '<Privileged>true</Privileged>')
open(p, 'w', encoding='utf-8-sig', newline='').write(s)
register_in_config(root, 'CommonModule', n)
write_bsl(root, f'CommonModules/{n}/Ext/Module.bsl', open(os.path.join(B, n + '.bsl'), encoding='utf-8').read())
print('stage9 ok')
