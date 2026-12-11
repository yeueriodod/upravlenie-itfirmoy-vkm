# -*- coding: utf-8 -*-
"""Генератор XML-объектов конфигурации (формат конфигуратора 2.20) для диплома ВКМ_.
Пишет в рабочую копию выгрузки, регистрирует объекты в Configuration.xml.
Запуск: python -X utf8 -I stageN.py <папка xml-work>
"""
import os, uuid, re

HEADER = open(os.path.join(os.path.dirname(__file__), 'header.txt'), encoding='utf-8').read().strip()
BOM = '﻿'


_N = [0]


def U():
    # детерминированно по порядку вызовов: повторный прогон даёт те же идентификаторы
    _N[0] += 1
    return str(uuid.uuid5(uuid.UUID('6f1c1c3e-0a53-4a6e-9c1d-7b0e5d2a9f11'), str(_N[0])))


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def syn(text, ind):
    t = '\t' * ind
    return (f'{t}<Synonym>\n{t}\t<v8:item>\n{t}\t\t<v8:lang>ru</v8:lang>\n'
            f'{t}\t\t<v8:content>{esc(text)}</v8:content>\n{t}\t</v8:item>\n{t}</Synonym>\n')


def gtype(kind, name, cat, ind):
    t = '\t' * ind
    return (f'{t}<xr:GeneratedType name="{kind}.{name}" category="{cat}">\n'
            f'{t}\t<xr:TypeId>{U()}</xr:TypeId>\n{t}\t<xr:ValueId>{U()}</xr:ValueId>\n{t}</xr:GeneratedType>\n')


# ---- типы ----
def T_str(n=0):
    q = f'<v8:StringQualifiers><v8:Length>{n}</v8:Length><v8:AllowedLength>Variable</v8:AllowedLength></v8:StringQualifiers>'
    return f'<v8:Type>xs:string</v8:Type>{q}'


def T_num(d, f=0, nonneg=False):
    s = 'Nonnegative' if nonneg else 'Any'
    return (f'<v8:Type>xs:decimal</v8:Type><v8:NumberQualifiers><v8:Digits>{d}</v8:Digits>'
            f'<v8:FractionDigits>{f}</v8:FractionDigits><v8:AllowedSign>{s}</v8:AllowedSign></v8:NumberQualifiers>')


def T_date(part='Date'):
    return f'<v8:Type>xs:dateTime</v8:Type><v8:DateQualifiers><v8:DateFractions>{part}</v8:DateFractions></v8:DateQualifiers>'


T_bool = '<v8:Type>xs:boolean</v8:Type>'


def T_ref(kind, name):
    return f'<v8:Type>cfg:{kind}Ref.{name}</v8:Type>'


def type_block(t, ind):
    tb = '\t' * ind
    body = ''.join(f'{tb}\t{x}\n' for x in re.findall(r'<v8:(?:Type|TypeSet)>.*?</v8:(?:Type|TypeSet)>|<v8:\w+Qualifiers>.*?</v8:\w+Qualifiers>', t))
    return f'{tb}<Type>\n{body}{tb}</Type>\n'


def attr_xml(tag, name, title, t, ind, kind='attr', fill_check='DontCheck', extra=None):
    """tag: Attribute|Resource|Dimension; kind: attr|dim|res|reg_attr|catalog"""
    i = '\t' * ind
    p = '\t' * (ind + 1)
    s = f'{i}<{tag} uuid="{U()}">\n{p}<Properties>\n'
    q = '\t' * (ind + 2)
    s += f'{q}<Name>{name}</Name>\n' + syn(title, ind + 2) + f'{q}<Comment/>\n' + type_block(t, ind + 2)
    s += (f'{q}<PasswordMode>false</PasswordMode>\n{q}<Format/>\n{q}<EditFormat/>\n{q}<ToolTip/>\n'
          f'{q}<MarkNegatives>false</MarkNegatives>\n{q}<Mask/>\n{q}<MultiLine>{"true" if "unlimited" in (extra or "") else "false"}</MultiLine>\n'
          f'{q}<ExtendedEdit>false</ExtendedEdit>\n{q}<MinValue xsi:nil="true"/>\n{q}<MaxValue xsi:nil="true"/>\n')
    if tag == 'Attribute' and kind in ('attr', 'catalog') and ind < 5:
        s += f'{q}<FillFromFillingValue>false</FillFromFillingValue>\n{q}<FillValue xsi:nil="true"/>\n'
    s += (f'{q}<FillChecking>{fill_check}</FillChecking>\n{q}<ChoiceFoldersAndItems>Items</ChoiceFoldersAndItems>\n'
          f'{q}<ChoiceParameterLinks/>\n{q}<ChoiceParameters/>\n{q}<QuickChoice>Auto</QuickChoice>\n'
          f'{q}<CreateOnInput>Auto</CreateOnInput>\n{q}<ChoiceForm/>\n{q}<LinkByType/>\n{q}<ChoiceHistoryOnInput>Auto</ChoiceHistoryOnInput>\n')
    if tag == 'Dimension':
        s += f'{q}<DenyIncompleteValues>false</DenyIncompleteValues>\n{q}<Indexing>Index</Indexing>\n{q}<FullTextSearch>Use</FullTextSearch>\n{q}<UseInTotals>true</UseInTotals>\n'
    elif tag == 'Resource':
        s += f'{q}<FullTextSearch>Use</FullTextSearch>\n'
    else:
        if kind == 'catalog':
            s += f'{q}<Use>ForItem</Use>\n'
        if kind != 'tp':
            s += f'{q}<Indexing>DontIndex</Indexing>\n{q}<FullTextSearch>Use</FullTextSearch>\n{q}<DataHistory>Use</DataHistory>\n'
    s += f'{p}</Properties>\n{i}</{tag}>\n'
    return s


def wrap(body):
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + HEADER + '\n' + body + '</MetaDataObject>'


def write(root, rel, text, bom=False):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write((BOM if bom else '') + text)


def write_bsl(root, rel, text):
    write(root, rel, text.replace('\r\n', '\n').replace('\n', '\r\n'), bom=True)


# ---- объекты ----
def constant(name, title, t):
    b = f'\t<Constant uuid="{U()}">\n\t\t<InternalInfo>\n'
    b += gtype('ConstantManager', name, 'Manager', 3) + gtype('ConstantValueManager', name, 'ValueManager', 3) + gtype('ConstantValueKey', name, 'ValueKey', 3)
    b += '\t\t</InternalInfo>\n\t\t<Properties>\n'
    b += f'\t\t\t<Name>{name}</Name>\n' + syn(title, 3) + '\t\t\t<Comment/>\n' + type_block(t, 3)
    b += ('\t\t\t<UseStandardCommands>false</UseStandardCommands>\n\t\t\t<DefaultForm/>\n\t\t\t<ExtendedPresentation/>\n\t\t\t<Explanation/>\n'
          '\t\t\t<PasswordMode>false</PasswordMode>\n\t\t\t<Format/>\n\t\t\t<EditFormat/>\n\t\t\t<ToolTip/>\n\t\t\t<MarkNegatives>false</MarkNegatives>\n'
          '\t\t\t<Mask/>\n\t\t\t<MultiLine>false</MultiLine>\n\t\t\t<ExtendedEdit>false</ExtendedEdit>\n\t\t\t<MinValue xsi:nil="true"/>\n\t\t\t<MaxValue xsi:nil="true"/>\n'
          '\t\t\t<FillChecking>DontCheck</FillChecking>\n\t\t\t<ChoiceFoldersAndItems>Items</ChoiceFoldersAndItems>\n\t\t\t<ChoiceParameterLinks/>\n\t\t\t<ChoiceParameters/>\n'
          '\t\t\t<QuickChoice>Auto</QuickChoice>\n\t\t\t<ChoiceForm/>\n\t\t\t<LinkByType/>\n\t\t\t<ChoiceHistoryOnInput>Auto</ChoiceHistoryOnInput>\n'
          '\t\t\t<DataLockControlMode>Managed</DataLockControlMode>\n\t\t\t<DataHistory>DontUse</DataHistory>\n'
          '\t\t\t<UpdateDataHistoryImmediatelyAfterWrite>false</UpdateDataHistoryImmediatelyAfterWrite>\n'
          '\t\t\t<ExecuteAfterWriteDataHistoryVersionProcessing>false</ExecuteAfterWriteDataHistoryVersionProcessing>\n')
    b += '\t\t</Properties>\n\t</Constant>\n'
    return wrap(b)


def catalog(name, title, obj_title, attrs_xml='', code_len=9, desc_len=150, autonum=True, ts_xml=''):
    b = f'\t<Catalog uuid="{U()}">\n\t\t<InternalInfo>\n'
    for k, c in (('CatalogObject', 'Object'), ('CatalogRef', 'Ref'), ('CatalogSelection', 'Selection'), ('CatalogList', 'List'), ('CatalogManager', 'Manager')):
        b += gtype(k, name, c, 3)
    b += '\t\t</InternalInfo>\n\t\t<Properties>\n'
    b += f'\t\t\t<Name>{name}</Name>\n' + syn(title, 3) + '\t\t\t<Comment/>\n'
    b += ('\t\t\t<Hierarchical>false</Hierarchical>\n\t\t\t<HierarchyType>HierarchyFoldersAndItems</HierarchyType>\n\t\t\t<LimitLevelCount>false</LimitLevelCount>\n'
          '\t\t\t<LevelCount>2</LevelCount>\n\t\t\t<FoldersOnTop>true</FoldersOnTop>\n\t\t\t<UseStandardCommands>true</UseStandardCommands>\n'
          f'\t\t\t<Owners/>\n\t\t\t<SubordinationUse>ToItems</SubordinationUse>\n\t\t\t<CodeLength>{code_len}</CodeLength>\n\t\t\t<DescriptionLength>{desc_len}</DescriptionLength>\n'
          '\t\t\t<CodeType>String</CodeType>\n\t\t\t<CodeAllowedLength>Variable</CodeAllowedLength>\n\t\t\t<CodeSeries>WholeCatalog</CodeSeries>\n'
          f'\t\t\t<CheckUnique>true</CheckUnique>\n\t\t\t<Autonumbering>{"true" if autonum else "false"}</Autonumbering>\n\t\t\t<DefaultPresentation>AsDescription</DefaultPresentation>\n'
          '\t\t\t<Characteristics/>\n\t\t\t<PredefinedDataUpdate>Auto</PredefinedDataUpdate>\n\t\t\t<EditType>InDialog</EditType>\n\t\t\t<QuickChoice>false</QuickChoice>\n'
          '\t\t\t<ChoiceMode>BothWays</ChoiceMode>\n'
          + ('\t\t\t<InputByString/>\n' if code_len == 0 and desc_len == 0 else
             f'\t\t\t<InputByString>\n\t\t\t\t<xr:Field>Catalog.{name}.StandardAttribute.Description</xr:Field>\n\t\t\t\t<xr:Field>Catalog.{name}.StandardAttribute.Code</xr:Field>\n\t\t\t</InputByString>\n') +
          '\t\t\t<SearchStringModeOnInputByString>Begin</SearchStringModeOnInputByString>\n\t\t\t<FullTextSearchOnInputByString>DontUse</FullTextSearchOnInputByString>\n'
          '\t\t\t<ChoiceDataGetModeOnInputByString>Directly</ChoiceDataGetModeOnInputByString>\n\t\t\t<DefaultObjectForm/>\n\t\t\t<DefaultFolderForm/>\n\t\t\t<DefaultListForm/>\n'
          '\t\t\t<DefaultChoiceForm/>\n\t\t\t<DefaultFolderChoiceForm/>\n\t\t\t<AuxiliaryObjectForm/>\n\t\t\t<AuxiliaryFolderForm/>\n\t\t\t<AuxiliaryListForm/>\n'
          '\t\t\t<AuxiliaryChoiceForm/>\n\t\t\t<AuxiliaryFolderChoiceForm/>\n\t\t\t<IncludeHelpInContents>false</IncludeHelpInContents>\n\t\t\t<BasedOn/>\n'
          '\t\t\t<DataLockFields/>\n\t\t\t<DataLockControlMode>Managed</DataLockControlMode>\n\t\t\t<FullTextSearch>Use</FullTextSearch>\n')
    b += '\t\t\t<ObjectPresentation>\n\t\t\t\t<v8:item>\n\t\t\t\t\t<v8:lang>ru</v8:lang>\n' + f'\t\t\t\t\t<v8:content>{esc(obj_title)}</v8:content>\n\t\t\t\t</v8:item>\n\t\t\t</ObjectPresentation>\n'
    b += ('\t\t\t<ExtendedObjectPresentation/>\n\t\t\t<ListPresentation/>\n\t\t\t<ExtendedListPresentation/>\n\t\t\t<Explanation/>\n\t\t\t<CreateOnInput>Use</CreateOnInput>\n'
          '\t\t\t<ChoiceHistoryOnInput>Auto</ChoiceHistoryOnInput>\n\t\t\t<DataHistory>DontUse</DataHistory>\n'
          '\t\t\t<UpdateDataHistoryImmediatelyAfterWrite>false</UpdateDataHistoryImmediatelyAfterWrite>\n'
          '\t\t\t<ExecuteAfterWriteDataHistoryVersionProcessing>false</ExecuteAfterWriteDataHistoryVersionProcessing>\n\t\t</Properties>\n')
    b += ('\t\t<ChildObjects>\n' + attrs_xml + ts_xml + '\t\t</ChildObjects>\n') if (attrs_xml or ts_xml) else '\t\t<ChildObjects/>\n'
    b += '\t</Catalog>\n'
    return wrap(b)


def tabular(owner_kind, owner, name, title, attrs_xml):
    b = f'\t\t\t<TabularSection uuid="{U()}">\n\t\t\t\t<InternalInfo>\n'
    b += gtype(f'{owner_kind}TabularSection', f'{owner}.{name}', 'TabularSection', 5)
    b += gtype(f'{owner_kind}TabularSectionRow', f'{owner}.{name}', 'TabularSectionRow', 5)
    b += '\t\t\t\t</InternalInfo>\n\t\t\t\t<Properties>\n'
    b += f'\t\t\t\t\t<Name>{name}</Name>\n' + syn(title, 5) + '\t\t\t\t\t<Comment/>\n\t\t\t\t\t<ToolTip/>\n\t\t\t\t\t<FillChecking>DontCheck</FillChecking>\n'
    b += '\t\t\t\t</Properties>\n\t\t\t\t<ChildObjects>\n' + attrs_xml + '\t\t\t\t</ChildObjects>\n\t\t\t</TabularSection>\n'
    return b


def document(name, title, list_title, attrs_xml, ts_xml, registers=(), numlen=9):
    b = f'\t<Document uuid="{U()}">\n\t\t<InternalInfo>\n'
    for k, c in (('DocumentObject', 'Object'), ('DocumentRef', 'Ref'), ('DocumentSelection', 'Selection'), ('DocumentList', 'List'), ('DocumentManager', 'Manager')):
        b += gtype(k, name, c, 3)
    b += '\t\t</InternalInfo>\n\t\t<Properties>\n'
    b += f'\t\t\t<Name>{name}</Name>\n' + syn(title, 3) + '\t\t\t<Comment/>\n'
    b += ('\t\t\t<UseStandardCommands>true</UseStandardCommands>\n\t\t\t<Numerator/>\n\t\t\t<NumberType>String</NumberType>\n'
          f'\t\t\t<NumberLength>{numlen}</NumberLength>\n\t\t\t<NumberAllowedLength>Variable</NumberAllowedLength>\n\t\t\t<NumberPeriodicity>Nonperiodical</NumberPeriodicity>\n'
          '\t\t\t<CheckUnique>true</CheckUnique>\n\t\t\t<Autonumbering>true</Autonumbering>\n\t\t\t<Characteristics/>\n\t\t\t<BasedOn/>\n'
          f'\t\t\t<InputByString>\n\t\t\t\t<xr:Field>Document.{name}.StandardAttribute.Number</xr:Field>\n\t\t\t</InputByString>\n'
          '\t\t\t<CreateOnInput>Use</CreateOnInput>\n\t\t\t<SearchStringModeOnInputByString>Begin</SearchStringModeOnInputByString>\n'
          '\t\t\t<FullTextSearchOnInputByString>DontUse</FullTextSearchOnInputByString>\n\t\t\t<ChoiceDataGetModeOnInputByString>Directly</ChoiceDataGetModeOnInputByString>\n'
          '\t\t\t<DefaultObjectForm/>\n\t\t\t<DefaultListForm/>\n\t\t\t<DefaultChoiceForm/>\n\t\t\t<AuxiliaryObjectForm/>\n\t\t\t<AuxiliaryListForm/>\n\t\t\t<AuxiliaryChoiceForm/>\n'
          '\t\t\t<Posting>Allow</Posting>\n\t\t\t<RealTimePosting>Allow</RealTimePosting>\n\t\t\t<RegisterRecordsDeletion>AutoDeleteOnUnpost</RegisterRecordsDeletion>\n'
          '\t\t\t<RegisterRecordsWritingOnPost>WriteSelected</RegisterRecordsWritingOnPost>\n\t\t\t<SequenceFilling>AutoFill</SequenceFilling>\n')
    if registers:
        b += '\t\t\t<RegisterRecords>\n' + ''.join(f'\t\t\t\t<xr:Item xsi:type="xr:MDObjectRef">{r}</xr:Item>\n' for r in registers) + '\t\t\t</RegisterRecords>\n'
    else:
        b += '\t\t\t<RegisterRecords/>\n'
    b += ('\t\t\t<PostInPrivilegedMode>true</PostInPrivilegedMode>\n\t\t\t<UnpostInPrivilegedMode>true</UnpostInPrivilegedMode>\n\t\t\t<IncludeHelpInContents>false</IncludeHelpInContents>\n'
          '\t\t\t<DataLockFields/>\n\t\t\t<DataLockControlMode>Managed</DataLockControlMode>\n\t\t\t<FullTextSearch>Use</FullTextSearch>\n\t\t\t<ObjectPresentation/>\n'
          '\t\t\t<ExtendedObjectPresentation/>\n')
    b += '\t\t\t<ListPresentation>\n\t\t\t\t<v8:item>\n\t\t\t\t\t<v8:lang>ru</v8:lang>\n' + f'\t\t\t\t\t<v8:content>{esc(list_title)}</v8:content>\n\t\t\t\t</v8:item>\n\t\t\t</ListPresentation>\n'
    b += ('\t\t\t<ExtendedListPresentation/>\n\t\t\t<Explanation/>\n\t\t\t<ChoiceHistoryOnInput>Auto</ChoiceHistoryOnInput>\n\t\t\t<DataHistory>DontUse</DataHistory>\n'
          '\t\t\t<UpdateDataHistoryImmediatelyAfterWrite>false</UpdateDataHistoryImmediatelyAfterWrite>\n'
          '\t\t\t<ExecuteAfterWriteDataHistoryVersionProcessing>false</ExecuteAfterWriteDataHistoryVersionProcessing>\n\t\t</Properties>\n')
    b += '\t\t<ChildObjects>\n' + attrs_xml + ts_xml + '\t\t</ChildObjects>\n\t</Document>\n'
    return wrap(b)


def acc_register(name, title, dims, ress, reg_type='Turnovers'):
    b = f'\t<AccumulationRegister uuid="{U()}">\n\t\t<InternalInfo>\n'
    for k, c in (('AccumulationRegisterRecord', 'Record'), ('AccumulationRegisterManager', 'Manager'), ('AccumulationRegisterSelection', 'Selection'),
                 ('AccumulationRegisterList', 'List'), ('AccumulationRegisterRecordSet', 'RecordSet'), ('AccumulationRegisterRecordKey', 'RecordKey')):
        b += gtype(k, name, c, 3)
    b += '\t\t</InternalInfo>\n\t\t<Properties>\n' + f'\t\t\t<Name>{name}</Name>\n' + syn(title, 3) + '\t\t\t<Comment/>\n'
    b += ('\t\t\t<UseStandardCommands>true</UseStandardCommands>\n\t\t\t<DefaultListForm/>\n\t\t\t<AuxiliaryListForm/>\n'
          f'\t\t\t<RegisterType>{reg_type}</RegisterType>\n\t\t\t<IncludeHelpInContents>false</IncludeHelpInContents>\n\t\t\t<DataLockControlMode>Managed</DataLockControlMode>\n'
          '\t\t\t<FullTextSearch>DontUse</FullTextSearch>\n\t\t\t<EnableTotalsSplitting>true</EnableTotalsSplitting>\n\t\t\t<ListPresentation/>\n'
          '\t\t\t<ExtendedListPresentation/>\n\t\t\t<Explanation/>\n\t\t</Properties>\n\t\t<ChildObjects>\n')
    b += ''.join(attr_xml('Resource', n, t_, ty, 3) for n, t_, ty in ress)
    b += ''.join(attr_xml('Dimension', n, t_, ty, 3) for n, t_, ty in dims)
    b += '\t\t</ChildObjects>\n\t</AccumulationRegister>\n'
    return wrap(b)


def scheduled_job(name, title, method, key=None):
    b = f'\t<ScheduledJob uuid="{U()}">\n\t\t<Properties>\n\t\t\t<Name>{name}</Name>\n' + syn(title, 3)
    b += (f'\t\t\t<Comment/>\n\t\t\t<MethodName>{method}</MethodName>\n\t\t\t<Description>{esc(title)}</Description>\n\t\t\t<Key>{key or ""}</Key>\n'
          '\t\t\t<Use>false</Use>\n\t\t\t<Predefined>false</Predefined>\n\t\t\t<RestartCountOnFailure>3</RestartCountOnFailure>\n'
          '\t\t\t<RestartIntervalOnFailure>10</RestartIntervalOnFailure>\n\t\t</Properties>\n\t</ScheduledJob>\n')
    return wrap(b)


def common_module(name, title, server=True, client=False, server_call=False, privileged=False):
    b = f'\t<CommonModule uuid="{U()}">\n\t\t<Properties>\n\t\t\t<Name>{name}</Name>\n' + syn(title, 3)
    b += (f'\t\t\t<Comment/>\n\t\t\t<Global>false</Global>\n\t\t\t<ClientManagedApplication>{str(client).lower()}</ClientManagedApplication>\n'
          f'\t\t\t<Server>{str(server).lower()}</Server>\n\t\t\t<ExternalConnection>false</ExternalConnection>\n\t\t\t<ClientOrdinaryApplication>false</ClientOrdinaryApplication>\n'
          f'\t\t\t<ServerCall>{str(server_call).lower()}</ServerCall>\n\t\t\t<Privileged>{str(privileged).lower()}</Privileged>\n\t\t\t<ReturnValuesReuse>DontUse</ReturnValuesReuse>\n'
          '\t\t</Properties>\n\t</CommonModule>\n')
    return wrap(b)


def register_in_config(root, kind, name):
    """Добавить <Kind>name</Kind> в ChildObjects Configuration.xml, если ещё нет."""
    p = os.path.join(root, 'Configuration.xml')
    s = open(p, encoding='utf-8-sig', newline='').read()
    tag = f'<{kind}>{name}</{kind}>'
    if tag in s:
        return
    # вставляем после последнего элемента того же вида, иначе перед </ChildObjects>
    m = list(re.finditer(rf'[ \t]*<{kind}>[^<]*</{kind}>\r?\n', s))
    line = f'\t\t\t{tag}\r\n'
    if m:
        pos = m[-1].end()
    else:
        pos = s.rfind('</ChildObjects>')
        pos = s.rfind('\n', 0, pos) + 1
    s = s[:pos] + line + s[pos:]
    open(p, 'w', encoding='utf-8-sig', newline='').write(s)


def subsystem(name, title, content):
    b = f'\t<Subsystem uuid="{U()}">\n\t\t<Properties>\n\t\t\t<Name>{name}</Name>\n' + syn(title, 3)
    b += ('\t\t\t<Comment/>\n\t\t\t<IncludeHelpInContents>true</IncludeHelpInContents>\n\t\t\t<IncludeInCommandInterface>true</IncludeInCommandInterface>\n'
          '\t\t\t<UseOneCommand>false</UseOneCommand>\n\t\t\t<Explanation/>\n\t\t\t<Content>\n')
    b += ''.join(f'\t\t\t\t<xr:Item xsi:type="xr:MDObjectRef">{c}</xr:Item>\n' for c in content)
    b += '\t\t\t</Content>\n\t\t</Properties>\n\t\t<ChildObjects/>\n\t</Subsystem>\n'
    return wrap(b)


# ---- формы и обработки ----
FORM_HEADER = open(os.path.join(os.path.dirname(__file__), 'header_form.txt'), encoding='utf-8').read().strip()


def title_xml(text, ind, tag='Title'):
    t = '\t' * ind
    return f'{t}<{tag}>\n{t}\t<v8:item>\n{t}\t\t<v8:lang>ru</v8:lang>\n{t}\t\t<v8:content>{esc(text)}</v8:content>\n{t}\t</v8:item>\n{t}</{tag}>\n'


class Ids:
    def __init__(self, start=1):
        self.n = start - 1

    def __call__(self):
        self.n += 1
        return self.n


def input_field(ids, name, path, ind, extra='', readonly=False):
    t = '\t' * ind
    a, b, c = ids(), ids(), ids()
    s = f'{t}<InputField name="{name}" id="{a}">\n{t}\t<DataPath>{path}</DataPath>\n'
    if readonly:
        s += f'{t}\t<ReadOnly>true</ReadOnly>\n'
    s += extra
    s += f'{t}\t<ContextMenu name="{name}КонтекстноеМеню" id="{b}"/>\n{t}\t<ExtendedTooltip name="{name}РасширеннаяПодсказка" id="{c}"/>\n{t}</InputField>\n'
    return s


def button(ids, name, command, ind, default=False):
    t = '\t' * ind
    a, b = ids(), ids()
    s = f'{t}<Button name="{name}" id="{a}">\n{t}\t<Type>CommandBarButton</Type>\n'
    if default:
        s += f'{t}\t<DefaultButton>true</DefaultButton>\n'
    s += f'{t}\t<CommandName>Form.Command.{command}</CommandName>\n{t}\t<ExtendedTooltip name="{name}РасширеннаяПодсказка" id="{b}"/>\n{t}</Button>\n'
    return s


def form_descriptor(name, title):
    b = f'\t<Form uuid="{U()}">\n\t\t<Properties>\n\t\t\t<Name>{name}</Name>\n' + syn(title, 3)
    b += ('\t\t\t<Comment/>\n\t\t\t<FormType>Managed</FormType>\n\t\t\t<IncludeHelpInContents>false</IncludeHelpInContents>\n\t\t\t<UsePurposes>\n'
          '\t\t\t\t<v8:Value xsi:type="app:ApplicationUsePurpose">PlatformApplication</v8:Value>\n'
          '\t\t\t\t<v8:Value xsi:type="app:ApplicationUsePurpose">MobilePlatformApplication</v8:Value>\n\t\t\t</UsePurposes>\n\t\t</Properties>\n\t</Form>\n')
    return wrap(b)


def form_xml(body):
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + FORM_HEADER + '\n' + body + '</Form>'


def dataprocessor(name, title, attrs_xml, ts_xml, forms=()):
    b = f'\t<DataProcessor uuid="{U()}">\n\t\t<InternalInfo>\n'
    b += gtype('DataProcessorObject', name, 'Object', 3) + gtype('DataProcessorManager', name, 'Manager', 3)
    b += '\t\t</InternalInfo>\n\t\t<Properties>\n' + f'\t\t\t<Name>{name}</Name>\n' + syn(title, 3) + '\t\t\t<Comment/>\n'
    b += ('\t\t\t<UseStandardCommands>true</UseStandardCommands>\n\t\t\t<DefaultForm>' +
          (f'DataProcessor.{name}.Form.{forms[0]}' if forms else '') + '</DefaultForm>\n\t\t\t<AuxiliaryForm/>\n'
          '\t\t\t<IncludeHelpInContents>false</IncludeHelpInContents>\n\t\t\t<ExtendedPresentation/>\n\t\t\t<Explanation/>\n\t\t</Properties>\n\t\t<ChildObjects>\n')
    b += attrs_xml + ts_xml + ''.join(f'\t\t\t<Form>{f}</Form>\n' for f in forms) + '\t\t</ChildObjects>\n\t</DataProcessor>\n'
    return wrap(b)


# ---- клоны объектов из выгрузки ЗУП (планы видов расчёта, регистры расчёта) ----
ZUP = 'S:/1C-MCP/bases/zup'
GUID_RE = re.compile(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}')


def clone_template(rel_src, old, new, title_old, title_new, children, subs=()):
    s = open(os.path.join(ZUP, rel_src), encoding='utf-8-sig', newline='').read().replace('\r\n', '\n')
    i = s.index('<ChildObjects>')
    j = s.rindex('</ChildObjects>') + len('</ChildObjects>')
    s = s[:i] + ('<ChildObjects>\n' + children + '\t\t</ChildObjects>' if children else '<ChildObjects/>') + s[j:]
    s = s.replace('version="2.21"', 'version="2.20"')
    s = re.sub(r'<Characteristics>.*?</Characteristics>', '<Characteristics/>', s, flags=re.S)
    s = re.sub(r'<((?:Default|Auxiliary)\w*Form)>[^<]+</\1>', r'<\1/>', s)
    s = re.sub(r'<BasedOn>.*?</BasedOn>', '<BasedOn/>', s, flags=re.S)
    s = re.sub(rf'(?<=[.>]){old}(?=["<.])', new, s)
    s = s.replace(f'<v8:content>{title_old}</v8:content>', f'<v8:content>{title_new}</v8:content>')
    for a, b in subs:
        s = re.sub(a, b, s, flags=re.S)
    m = {}

    def g(mo):
        k = mo.group(0)
        if k not in m:
            m[k] = str(uuid.uuid5(uuid.UUID('1b7e0c64-5a1f-4c27-8d3a-2f5b9e6c0d44'), new + k))
        return m[k]
    s = GUID_RE.sub(g, s)
    return '\ufeff' + s.replace('\n', '\r\n') if False else s


def predefined_calc(items):
    """items: [(name, code, description)] -> содержимое Ext/Predefined.xml для плана видов расчёта."""
    b = ('<?xml version="1.0" encoding="UTF-8"?>\n<PredefinedData xmlns="http://v8.1c.ru/8.3/xcf/predef" xmlns:v8="http://v8.1c.ru/8.1/data/core" '
         'xmlns:xr="http://v8.1c.ru/8.3/xcf/readable" xmlns:xs="http://www.w3.org/2001/XMLSchema" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:type="CalculationTypePredefinedItems" version="2.20">\n')
    for name, code, desc in items:
        b += (f'\t<Item id="{U()}">\n\t\t<Name>{name}</Name>\n\t\t<Code>{code}</Code>\n\t\t<Description>{esc(desc)}</Description>\n'
              '\t\t<ActionPeriodIsBase>false</ActionPeriodIsBase>\n\t</Item>\n')
    return b + '</PredefinedData>'


def info_register(name, title, periodicity, dims, ress):
    b = f'\t<InformationRegister uuid="{U()}">\n\t\t<InternalInfo>\n'
    for k, c in (('InformationRegisterRecord', 'Record'), ('InformationRegisterManager', 'Manager'), ('InformationRegisterSelection', 'Selection'),
                 ('InformationRegisterList', 'List'), ('InformationRegisterRecordSet', 'RecordSet'), ('InformationRegisterRecordKey', 'RecordKey'),
                 ('InformationRegisterRecordManager', 'RecordManager')):
        b += gtype(k, name, c, 3)
    per = periodicity != 'Nonperiodical'
    b += '\t\t</InternalInfo>\n\t\t<Properties>\n' + f'\t\t\t<Name>{name}</Name>\n' + syn(title, 3) + '\t\t\t<Comment/>\n'
    b += ('\t\t\t<UseStandardCommands>true</UseStandardCommands>\n\t\t\t<EditType>InDialog</EditType>\n\t\t\t<DefaultRecordForm/>\n\t\t\t<DefaultListForm/>\n'
          '\t\t\t<AuxiliaryRecordForm/>\n\t\t\t<AuxiliaryListForm/>\n'
          f'\t\t\t<InformationRegisterPeriodicity>{periodicity}</InformationRegisterPeriodicity>\n\t\t\t<WriteMode>Independent</WriteMode>\n'
          f'\t\t\t<MainFilterOnPeriod>{str(per).lower()}</MainFilterOnPeriod>\n\t\t\t<IncludeHelpInContents>false</IncludeHelpInContents>\n'
          '\t\t\t<DataLockControlMode>Managed</DataLockControlMode>\n\t\t\t<FullTextSearch>DontUse</FullTextSearch>\n'
          '\t\t\t<EnableTotalsSliceFirst>false</EnableTotalsSliceFirst>\n\t\t\t<EnableTotalsSliceLast>false</EnableTotalsSliceLast>\n'
          '\t\t\t<RecordPresentation/>\n\t\t\t<ExtendedRecordPresentation/>\n\t\t\t<ListPresentation/>\n\t\t\t<ExtendedListPresentation/>\n\t\t\t<Explanation/>\n'
          '\t\t\t<DataHistory>DontUse</DataHistory>\n\t\t\t<UpdateDataHistoryImmediatelyAfterWrite>false</UpdateDataHistoryImmediatelyAfterWrite>\n'
          '\t\t\t<ExecuteAfterWriteDataHistoryVersionProcessing>false</ExecuteAfterWriteDataHistoryVersionProcessing>\n\t\t</Properties>\n\t\t<ChildObjects>\n')
    for n, t_, ty in ress:
        x = attr_xml('Resource', n, t_, ty, 3)
        x = x.replace('\t\t\t\t\t<FullTextSearch>Use</FullTextSearch>\n', '\t\t\t\t\t<Indexing>DontIndex</Indexing>\n\t\t\t\t\t<FullTextSearch>Use</FullTextSearch>\n\t\t\t\t\t<DataHistory>Use</DataHistory>\n')
        b += x
    for n, t_, ty in dims:
        x = attr_xml('Dimension', n, t_, ty, 3)
        x = re.sub(r'\t+<UseInTotals>true</UseInTotals>\n', '', x)
        x = re.sub(r'<DenyIncompleteValues>false</DenyIncompleteValues>\n(\t+)<Indexing>Index</Indexing>',
                   r'<DenyIncompleteValues>true</DenyIncompleteValues>\n\1<Master>true</Master>\n\1<MainFilter>true</MainFilter>\n\1<Indexing>Index</Indexing>', x)
        x = x.replace('<FullTextSearch>Use</FullTextSearch>\n', '<FullTextSearch>Use</FullTextSearch>\n\t\t\t\t\t<DataHistory>Use</DataHistory>\n')
        b += x
    b += '\t\t</ChildObjects>\n\t</InformationRegister>\n'
    return wrap(b)


def calc_children(dim_name, dim_title, dim_type, res_title='Результат'):
    r = attr_xml('Resource', 'Результат', res_title, T_num(15, 2), 3)
    d = attr_xml('Dimension', dim_name, dim_title, dim_type, 3)
    d = re.sub(r'<DenyIncompleteValues>false</DenyIncompleteValues>\n(\t+)<Indexing>Index</Indexing>\n(\t+)<FullTextSearch>Use</FullTextSearch>\n\t+<UseInTotals>true</UseInTotals>\n',
               r'<DenyIncompleteValues>true</DenyIncompleteValues>\n\1<BaseDimension>true</BaseDimension>\n\1<ScheduleLink/>\n\1<Indexing>DontIndex</Indexing>\n\2<FullTextSearch>Use</FullTextSearch>\n', d)
    return r + d


# ---- отчёты на СКД ----
SKD_HEADER = open(os.path.join(os.path.dirname(__file__), 'header_skd.txt'), encoding='utf-8').read().strip().lstrip('﻿')


def _title(text, ind, tag='title'):
    t = '\t' * ind
    return (f'{t}<{tag} xsi:type="v8:LocalStringType">\n{t}\t<v8:item>\n{t}\t\t<v8:lang>ru</v8:lang>\n'
            f'{t}\t\t<v8:content>{esc(text)}</v8:content>\n{t}\t</v8:item>\n{t}</{tag}>\n')


def skd_schema(title, query, fields, totals, period_default, extra_params=(), filters=(), order=None, selection=None, detail_group=None, year_default=None):
    """fields: [(имя, заголовок, измерение?)]; totals: [(имя, выражение)];
    period_default: (начало, конец) для стандартного периода; filters: [имя поля] - пользовательские отборы."""
    g = lambda: str(uuid.uuid4())
    s = '<?xml version="1.0" encoding="UTF-8"?>\n' + SKD_HEADER + '\n'
    s += '\t<dataSource>\n\t\t<name>ИсточникДанных1</name>\n\t\t<dataSourceType>Local</dataSourceType>\n\t</dataSource>\n'
    s += '\t<dataSet xsi:type="DataSetQuery">\n\t\t<name>НаборДанных1</name>\n'
    for name, ttl, dim in fields:
        s += f'\t\t<field xsi:type="DataSetFieldField">\n\t\t\t<dataPath>{name}</dataPath>\n\t\t\t<field>{name}</field>\n' + _title(ttl, 3)
        if dim:
            s += '\t\t\t<role>\n\t\t\t\t<dcscom:dimension>true</dcscom:dimension>\n\t\t\t</role>\n'
        s += '\t\t</field>\n'
    s += f'\t\t<dataSource>ИсточникДанных1</dataSource>\n\t\t<query>{esc(query)}</query>\n\t</dataSet>\n'
    for name, expr in totals:
        s += f'\t<totalField>\n\t\t<dataPath>{name}</dataPath>\n\t\t<expression>{esc(expr)}</expression>\n\t</totalField>\n'
    s += '\t<parameter>\n\t\t<name>Период</name>\n' + _title('Период', 2)
    s += ('\t\t<valueType>\n\t\t\t<v8:Type>v8:StandardPeriod</v8:Type>\n\t\t</valueType>\n\t\t<value xsi:type="v8:StandardPeriod">\n'
          '\t\t\t<v8:variant xsi:type="v8:StandardPeriodVariant">Custom</v8:variant>\n\t\t\t<v8:startDate>0001-01-01T00:00:00</v8:startDate>\n'
          '\t\t\t<v8:endDate>0001-01-01T00:00:00</v8:endDate>\n\t\t</value>\n\t\t<useRestriction>false</useRestriction>\n\t</parameter>\n')
    for pname, expr in (('НачалоПериода', '&Период.ДатаНачала'), ('КонецПериода', '&Период.ДатаОкончания')):
        s += (f'\t<parameter>\n\t\t<name>{pname}</name>\n\t\t<valueType>\n\t\t\t<v8:Type>xs:dateTime</v8:Type>\n\t\t\t<v8:DateQualifiers>\n'
              '\t\t\t\t<v8:DateFractions>DateTime</v8:DateFractions>\n\t\t\t</v8:DateQualifiers>\n\t\t</valueType>\n'
              '\t\t<value xsi:type="xs:dateTime">0001-01-01T00:00:00</value>\n\t\t<useRestriction>true</useRestriction>\n'
              f'\t\t<expression>{esc(expr)}</expression>\n\t</parameter>\n')
    for p in extra_params:
        s += p
    s += '\t<settingsVariant>\n\t\t<dcsset:name>Основной</dcsset:name>\n'
    s += ('\t\t<dcsset:presentation xsi:type="v8:LocalStringType">\n\t\t\t<v8:item>\n\t\t\t\t<v8:lang>ru</v8:lang>\n'
          f'\t\t\t\t<v8:content>{esc(title)}</v8:content>\n\t\t\t</v8:item>\n\t\t</dcsset:presentation>\n')
    s += '\t\t<dcsset:settings xmlns:style="http://v8.1c.ru/8.1/data/ui/style" xmlns:sys="http://v8.1c.ru/8.1/data/ui/fonts/system" xmlns:web="http://v8.1c.ru/8.1/data/ui/colors/web" xmlns:win="http://v8.1c.ru/8.1/data/ui/colors/windows">\n'
    sel = selection or [f[0] for f in fields]
    s += '\t\t\t<dcsset:selection>\n' + ''.join(
        f'\t\t\t\t<dcsset:item xsi:type="dcsset:SelectedItemField">\n\t\t\t\t\t<dcsset:field>{n}</dcsset:field>\n\t\t\t\t</dcsset:item>\n' for n in sel) + '\t\t\t</dcsset:selection>\n'
    if filters:
        s += '\t\t\t<dcsset:filter>\n' + ''.join(
            f'\t\t\t\t<dcsset:item xsi:type="dcsset:FilterItemComparison">\n\t\t\t\t\t<dcsset:use>false</dcsset:use>\n'
            f'\t\t\t\t\t<dcsset:left xsi:type="dcscor:Field">{n}</dcsset:left>\n\t\t\t\t\t<dcsset:comparisonType>Equal</dcsset:comparisonType>\n'
            f'\t\t\t\t\t<dcsset:userSettingID>{g()}</dcsset:userSettingID>\n\t\t\t\t</dcsset:item>\n' for n in filters) + '\t\t\t</dcsset:filter>\n'
    a, b = period_default
    s += ('\t\t\t<dcsset:dataParameters>\n\t\t\t\t<dcscor:item xsi:type="dcsset:SettingsParameterValue">\n\t\t\t\t\t<dcscor:parameter>Период</dcscor:parameter>\n'
          '\t\t\t\t\t<dcscor:value xsi:type="v8:StandardPeriod">\n\t\t\t\t\t\t<v8:variant xsi:type="v8:StandardPeriodVariant">Custom</v8:variant>\n'
          f'\t\t\t\t\t\t<v8:startDate>{a}T00:00:00</v8:startDate>\n\t\t\t\t\t\t<v8:endDate>{b}T23:59:59</v8:endDate>\n\t\t\t\t\t</dcscor:value>\n'
          f'\t\t\t\t\t<dcsset:userSettingID>{g()}</dcsset:userSettingID>\n\t\t\t\t</dcscor:item>\n')
    if year_default:
        s += ('\t\t\t\t<dcscor:item xsi:type="dcsset:SettingsParameterValue">\n\t\t\t\t\t<dcscor:parameter>Год</dcscor:parameter>\n'
              f'\t\t\t\t\t<dcscor:value xsi:type="xs:decimal">{year_default}</dcscor:value>\n'
              f'\t\t\t\t\t<dcsset:userSettingID>{g()}</dcsset:userSettingID>\n\t\t\t\t</dcscor:item>\n')
    s += '\t\t\t</dcsset:dataParameters>\n'
    s += '\t\t\t<dcsset:item xsi:type="dcsset:StructureItemGroup">\n'
    if order:
        s += '\t\t\t\t<dcsset:order>\n' + ''.join(
            f'\t\t\t\t\t<dcsset:item xsi:type="dcsset:OrderItemField">\n\t\t\t\t\t\t<dcsset:field>{n}</dcsset:field>\n\t\t\t\t\t\t<dcsset:orderType>Asc</dcsset:orderType>\n\t\t\t\t\t</dcsset:item>\n' for n in order) + '\t\t\t\t</dcsset:order>\n'
    s += '\t\t\t\t<dcsset:selection>\n\t\t\t\t\t<dcsset:item xsi:type="dcsset:SelectedItemAuto"/>\n\t\t\t\t</dcsset:selection>\n\t\t\t</dcsset:item>\n'
    s += '\t\t</dcsset:settings>\n\t</settingsVariant>\n</DataCompositionSchema>'
    return s


def report(name, title):
    b = f'\t<Report uuid="{U()}">\n\t\t<InternalInfo>\n' + gtype('ReportObject', name, 'Object', 3) + gtype('ReportManager', name, 'Manager', 3)
    b += '\t\t</InternalInfo>\n\t\t<Properties>\n' + f'\t\t\t<Name>{name}</Name>\n' + syn(title, 3) + '\t\t\t<Comment/>\n'
    b += ('\t\t\t<UseStandardCommands>true</UseStandardCommands>\n\t\t\t<DefaultForm/>\n\t\t\t<AuxiliaryForm/>\n'
          f'\t\t\t<MainDataCompositionSchema>Report.{name}.Template.ОсновнаяСхемаКомпоновкиДанных</MainDataCompositionSchema>\n'
          '\t\t\t<DefaultSettingsForm/>\n\t\t\t<AuxiliarySettingsForm/>\n\t\t\t<DefaultVariantForm/>\n\t\t\t<VariantsStorage/>\n\t\t\t<SettingsStorage/>\n'
          '\t\t\t<IncludeHelpInContents>false</IncludeHelpInContents>\n\t\t\t<ExtendedPresentation/>\n\t\t\t<Explanation/>\n\t\t</Properties>\n'
          '\t\t<ChildObjects>\n\t\t\t<Template>ОсновнаяСхемаКомпоновкиДанных</Template>\n\t\t</ChildObjects>\n\t</Report>\n')
    return wrap(b)


def skd_template_descriptor():
    b = f'\t<Template uuid="{U()}">\n\t\t<Properties>\n\t\t\t<Name>ОсновнаяСхемаКомпоновкиДанных</Name>\n' + syn('Основная схема компоновки данных', 3)
    b += '\t\t\t<Comment/>\n\t\t\t<TemplateType>DataCompositionSchema</TemplateType>\n\t\t</Properties>\n\t</Template>\n'
    return wrap(b)


# ---- роли ----
ROLE_HEADER = ('<?xml version="1.0" encoding="UTF-8"?>\n<Rights xmlns="http://v8.1c.ru/8.2/roles" xmlns:xs="http://www.w3.org/2001/XMLSchema" '
               'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:type="Rights" version="2.20">\n'
               '\t<setForNewObjects>false</setForNewObjects>\n\t<setForAttributesByDefault>true</setForAttributesByDefault>\n'
               '\t<independentRightsOfChildObjects>false</independentRightsOfChildObjects>\n')

R_DOC_FULL = ['Read', 'Insert', 'Update', 'Delete', 'Posting', 'UndoPosting', 'View', 'InteractiveInsert', 'Edit', 'InteractiveSetDeletionMark',
              'InteractiveClearDeletionMark', 'InteractiveDeleteMarked', 'InteractivePosting', 'InteractivePostingRegular', 'InteractiveUndoPosting',
              'InteractiveChangeOfPosted', 'InputByString']
R_DOC_READ = ['Read', 'View', 'InputByString']
R_CAT_FULL = ['Read', 'Insert', 'Update', 'Delete', 'View', 'InteractiveInsert', 'Edit', 'InteractiveSetDeletionMark', 'InteractiveClearDeletionMark',
              'InteractiveDeleteMarked', 'InputByString']
R_CAT_READ = ['Read', 'View', 'InputByString']
R_REG_READ = ['Read', 'View']
R_REG_WRITE = ['Read', 'Update', 'View', 'Edit']
R_REPORT = ['Use', 'View']
R_PROC = ['Use', 'View']
R_SUB = ['View']


def role(name, title, rights):
    d = f'\t<Role uuid="{U()}">\n\t\t<Properties>\n\t\t\t<Name>{name}</Name>\n' + syn(title, 3) + '\t\t\t<Comment/>\n\t\t</Properties>\n\t</Role>\n'
    r = ROLE_HEADER
    for obj, rs in rights:
        r += f'\t<object>\n\t\t<name>{obj}</name>\n' + ''.join(f'\t\t<right>\n\t\t\t<name>{x}</name>\n\t\t\t<value>true</value>\n\t\t</right>\n' for x in rs) + '\t</object>\n'
    r += '</Rights>'
    return wrap(d), r
