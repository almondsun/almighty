# Run once in the new apps-windows guest: it signs in on its own at each start,
# and has .NET, Microsoft's WinApp CLI and C:\lab\desk.ps1.
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$edition = (Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion').InstallationType
if ($edition -ne 'Server') { throw "This is '$edition', not the edition with the desktop." }

# Lima gave the user a random password, and left it in this file.
$password = Get-Content -Raw "$env:USERPROFILE\password.txt"
Set-LocalUser $env:USERNAME -PasswordNeverExpires $true
$logon = 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Winlogon'
$values = @{ AutoAdminLogon = '1'; DefaultUserName = $env:USERNAME; DefaultPassword = $password; DefaultDomainName = $env:COMPUTERNAME }
foreach ($v in $values.Keys) { Set-ItemProperty $logon $v $values[$v] }
# Lima's own single sign-in is used up: its counter would turn these off.
Remove-ItemProperty $logon AutoLogonCount -ErrorAction SilentlyContinue

New-Item -ItemType Directory -Force C:\lab | Out-Null
Move-Item -Force "$PSScriptRoot\desk.ps1" C:\lab\desk.ps1
Invoke-WebRequest https://dot.net/v1/dotnet-install.ps1 -OutFile C:\lab\dotnet-install.ps1
& C:\lab\dotnet-install.ps1 -Channel LTS -InstallDir 'C:\Program Files\dotnet'
Invoke-WebRequest https://github.com/microsoft/winappCli/releases/latest/download/winappcli-x64.zip -OutFile C:\lab\winapp.zip
Expand-Archive -Force C:\lab\winapp.zip 'C:\Program Files\winapp'
Remove-Item C:\lab\winapp.zip, C:\lab\dotnet-install.ps1
$winapp = (Get-ChildItem 'C:\Program Files\winapp' -Recurse -Filter winapp.exe)[0].DirectoryName
$path = [Environment]::GetEnvironmentVariable('Path', 'Machine')
[Environment]::SetEnvironmentVariable('Path', "$path;C:\Program Files\dotnet;$winapp;C:\lab", 'Machine')
foreach ($v in 'WINAPP_CLI_TELEMETRY_OPTOUT', 'DOTNET_CLI_TELEMETRY_OPTOUT', 'DOTNET_NOLOGO') {
  [Environment]::SetEnvironmentVariable($v, '1', 'Machine')
  Set-Item "env:$v" 1
}

# Nothing opens over the apps: not Server Manager, not the question about an
# unexpected shutdown, not a terminal for desk.ps1's hidden console.
Disable-ScheduledTask -TaskPath '\Microsoft\Windows\Server Manager\' -TaskName ServerManager | Out-Null
$reliability = 'HKLM:\SOFTWARE\Policies\Microsoft\Windows NT\Reliability'
New-Item -Force $reliability | Out-Null
foreach ($v in 'ShutdownReasonOn', 'ShutdownReasonUI') { Set-ItemProperty $reliability $v 0 -Type DWord }
$console = 'HKCU:\Console\%%Startup'
New-Item -Force $console | Out-Null
foreach ($v in 'DelegationConsole', 'DelegationTerminal') { Set-ItemProperty $console $v '{B23D10C0-E52E-411E-9D5B-C09FDF709C7D}' }
foreach ($tool in 'C:\Program Files\dotnet\dotnet.exe', "$winapp\winapp.exe") {
  & $tool --version
  if ($LASTEXITCODE) { throw "$tool does not run." }
}
Remove-Item $PSCommandPath
