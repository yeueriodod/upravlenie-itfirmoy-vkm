# Автономный прогон автотеста Vanessa Automation на чистой демобазе.
# Что делает: создаёт базу из demo-upravlenie-itfirmoy.dt, готовит настройки и копию feature с путём к эталону,
# запускает Vanessa с автозапуском сценария, ждёт конца и печатает итог по jUnit.
# Запуск: powershell -ExecutionPolicy Bypass -File va-run.ps1 -Vanessa C:\va\vanessa-automation-single.epf
# Нужно: платформа 1С 8.3.27 (путь -Bin), Vanessa Automation single (-Vanessa), файл .dt из Releases (-Dt).
param(
  [Parameter(Mandatory=$true)][string]$Vanessa,
  [string]$Dt = '',
  [string]$Bin = 'C:\Program Files\1cv8\8.3.27.2342\bin\',
  [string]$Work = '',
  [string]$UseIb = ''   # готовая чистая база (копия), если не надо создавать из .dt
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
if (-not $Dt) { $Dt = Join-Path $root '..\..\demo-upravlenie-itfirmoy.dt' }
if (-not $Work) { $Work = Join-Path $env:TEMP 'va-work' }
$tests = (Resolve-Path (Join-Path $root '..')).Path
$Dt = (Resolve-Path $Dt).Path
$exe = Join-Path $Bin '1cv8.exe'
Stop-Process -Name 1cv8,1cv8c -Force -ErrorAction SilentlyContinue
Start-Sleep 3
Remove-Item $Work -Recurse -Force -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force "$Work\out" | Out-Null
$ib = "$Work\ib"
# 1. Чистая база из демо-выгрузки (эталон отчёта повторяется только на ней)
if ($UseIb) { Copy-Item $UseIb $ib -Recurse } else {
Start-Process $exe -ArgumentList 'CREATEINFOBASE',"File=$ib",'/Out',"$Work\create.log" -Wait -WindowStyle Hidden
Start-Process $exe -ArgumentList 'DESIGNER','/F',$ib,'/DisableStartupDialogs','/DisableStartupMessages','/RestoreIB',$Dt,'/Out',"$Work\restore.log" -Wait -WindowStyle Hidden
Get-Content "$Work\restore.log" }
# 2. Feature с путём к эталону и настройки Vanessa (из шаблона)
$etalon = Join-Path $tests 'etalon_analiz_aktov.mxl'
$feat = "$Work\akty_klientam.feature"
(Get-Content (Join-Path $tests 'akty_klientam.feature') -Raw -Encoding UTF8).Replace('@@ETALON@@', $etalon) | Set-Content $feat -Encoding UTF8
$esc = { param($p) $p.Replace('\','\\') }
$json = (Get-Content (Join-Path $root 'VAParams.template.json') -Raw -Encoding UTF8).
  Replace('@@FEATURE@@', (& $esc $feat)).Replace('@@BIN@@', (& $esc $Bin)).Replace('@@IB@@', (& $esc $ib)).
  Replace('@@OUTFWD@@', ("$Work\out").Replace('\','/')).Replace('@@OUT@@', (& $esc "$Work\out"))
$cfg = "$Work\VAParams.json"
Set-Content $cfg $json -Encoding UTF8
# 3. Запуск. /TESTMANAGER обязателен. При первом открытии внешней обработки платформа спросит про безопасность:
#    один раз нажать "Не запрещать" (и "Не перезапускать", затем запустить скрипт ещё раз). Уведомление о лицензии - OK.
$a = @('ENTERPRISE','/F',$ib,'/NАдминистратор','/DisableStartupMessages','/DisableStartupDialogs','/Execute',$Vanessa,'/C',"StartFeaturePlayer;VAParams=$cfg",'/TESTMANAGER')
$pr = Start-Process $exe -ArgumentList $a -PassThru
if (-not $pr.WaitForExit(900000)) { 'ТАЙМАУТ 15 минут'; Stop-Process -Name 1cv8,1cv8c -Force -ErrorAction SilentlyContinue }
$x = Get-ChildItem "$Work\out\junit" -Filter *.xml -Recurse -ErrorAction SilentlyContinue | Select-Object -First 1
if ($x) { $t = Select-String -Path $x.FullName -Pattern '<testsuite ' | Select-Object -First 1; $t.Line.Trim(); "Отчёт: $($x.FullName)" } else { 'jUnit-отчёт не создан: прогон не дошёл до конца' }
