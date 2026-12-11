# Сценарные тесты на КОПИИ базы: демоданные, пользователи, затем ВКМ_ТестыДиплома. Запуск: powershell -File run-tests.ps1
param([string]$ib='C:\1C-work\ib', [string]$work='C:\1C-work\ib-tests', [string]$out='C:\1C-work\tests-summary.txt')
Remove-Item $work -Recurse -Force -ErrorAction SilentlyContinue
Copy-Item $ib $work -Recurse
$c = New-Object -ComObject "V83.COMConnector"
$conn = $c.Connect("File=`"$work`";")
$t = [System.__ComObject]
function Call($obj, $name) { $t.InvokeMember($name,[Reflection.BindingFlags]::InvokeMethod,$null,$obj,$null) }
function Prop($obj, $name) { $t.InvokeMember($name,[Reflection.BindingFlags]::GetProperty,$null,$obj,$null) }
$demo = Prop $conn 'ВКМ_ЗаполнениеДемоданных'
$null = Call $demo 'СоздатьДемоданные'
$null = Call $demo 'СоздатьДемоПользователейИДоступ'
$tests = Prop $conn 'ВКМ_ТестыДиплома'
Call $tests 'ЗапуститьТесты' | Out-File $out -Encoding utf8
Get-Content $out
