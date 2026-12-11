# Прогон демоданных на КОПИИ базы через COM и вывод машинной сводки. Запуск: powershell -File test-demo.ps1
param([string]$ib='C:\1C-work\ib', [string]$work='C:\1C-work\ib-test', [string]$out='C:\1C-work\demo-summary.txt')
Remove-Item $work -Recurse -Force -ErrorAction SilentlyContinue
Copy-Item $ib $work -Recurse
$c = New-Object -ComObject "V83.COMConnector"
$conn = $c.Connect("File=`"$work`";")
$t = [System.__ComObject]
function Call($obj, $name) { $t.InvokeMember($name,[Reflection.BindingFlags]::InvokeMethod,$null,$obj,$null) }
function Prop($obj, $name) { $t.InvokeMember($name,[Reflection.BindingFlags]::GetProperty,$null,$obj,$null) }
$demo = Prop $conn 'ВКМ_ЗаполнениеДемоданных'
"demo: " + (Call $demo 'СоздатьДемоданные')
try { "access: " + (Call $demo 'СоздатьДемоПользователейИДоступ') } catch { "access: ОШИБКА " + $_.Exception.Message }
$chk = Prop $conn 'ВКМ_ПроверкаДемоданных'
$sum = Call $chk 'Сводка'
$neg = Call $chk 'ПроведениеБезУсловийОтклоняется'
"negative=" + $neg | Out-File $out -Encoding utf8
$sum | Out-File $out -Append -Encoding utf8
Get-Content $out
