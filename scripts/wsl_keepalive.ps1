# WSL systemd services alone do not keep a distribution alive. Own one identifiable idle client.
$ErrorActionPreference='Stop'
$target=Join-Path $PSScriptRoot '../.tools/wsl-keepalive.local.json'
if(Test-Path -LiteralPath $target){
 $entry=Get-Content -Raw -LiteralPath $target | ConvertFrom-Json
 if(Get-Process -Id $entry.pid -ErrorAction SilentlyContinue){Write-Output 'Project WSL keepalive already running'; exit 0}
}
$process=Start-Process -FilePath wsl.exe -ArgumentList @('-d','Ubuntu','--','sleep','infinity') -WindowStyle Hidden -PassThru
@{pid=$process.Id;purpose='sqli-dbms WSL Docker keepalive'} | ConvertTo-Json | Set-Content -LiteralPath $target
Write-Output 'Started project-owned WSL keepalive; no OS idle/security setting changed'
