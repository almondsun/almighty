# Runs a PowerShell command in the signed-in desktop session, where windows and
# UI Automation live, waits for it, prints its output and exits with its exit
# code, or 1 when its last statement failed. A scheduled task starts it there.
# Usage: desk.ps1 '<command>' [-Wait seconds]
param([Parameter(Mandatory)][string]$Command, [int]$Wait = 600)
# A guest that has just started takes a few seconds to sign in.
for ($t = 0; -not (Get-Process explorer -ErrorAction SilentlyContinue); $t++) {
  if ($t -ge 90) { Write-Error 'Nobody is signed in to the desktop.'; exit 1 }
  Start-Sleep 1
}
$id = 'desk-' + [guid]::NewGuid().ToString('N').Substring(0, 8)
$dir = New-Item -ItemType Directory -Force "$env:ProgramData\desk\$id"
Set-Content "$dir\command.ps1" -Encoding UTF8 -Value @"
[Console]::OutputEncoding = New-Object Text.UTF8Encoding `$false
Set-Location '$($PWD.Path -replace "'", "''")'
$Command
`$ok = `$?; if (`$LASTEXITCODE) { exit `$LASTEXITCODE } elseif (-not `$ok) { exit 1 }
"@
# The result appears under its final name only once it is complete.
Set-Content "$dir\run.ps1" -Encoding UTF8 -Value @"
cmd /c "powershell -NoProfile -ExecutionPolicy Bypass -File $dir\command.ps1 >$dir\out 2>&1"
Set-Content '$dir\code.new' `$LASTEXITCODE
Move-Item '$dir\code.new' '$dir\code'
"@
schtasks /create /tn $id /tr "powershell -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File $dir\run.ps1" /sc once /st 23:59 /it /ru $env:USERNAME /f | Out-Null
if (-not $LASTEXITCODE) { schtasks /run /tn $id | Out-Null }
if ($LASTEXITCODE) { Write-Error 'The task could not be started in the desktop session.'; exit 1 }
for ($t = 0; -not (Test-Path "$dir\code") -and $t -lt $Wait; $t += 0.5) { Start-Sleep -Milliseconds 500 }
schtasks /delete /tn $id /f | Out-Null
[Console]::OutputEncoding = New-Object Text.UTF8Encoding $false
Get-Content "$dir\out" -Encoding UTF8 -ErrorAction SilentlyContinue
if (-not (Test-Path "$dir\code")) { Write-Error "Timed out after $Wait s."; exit 124 }
$code = [int](Get-Content "$dir\code")
Remove-Item -Recurse $dir -ErrorAction SilentlyContinue
exit $code
