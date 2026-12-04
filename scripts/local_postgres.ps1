param([switch]$Stop)
$ErrorActionPreference='Stop'
$root=(Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$bin=Join-Path $root '.tools/postgres16/pgsql/bin'
$data=Join-Path $root '.tools/pgdata'
if($Stop){ & "$bin/pg_ctl.exe" -D $data -m fast -w stop; exit $LASTEXITCODE }
if(!(Test-Path "$data/PG_VERSION")){
 $pw=Join-Path $root '.tools/pg-password'
 $bytes=New-Object byte[] 32
 [Security.Cryptography.RandomNumberGenerator]::Fill($bytes)
 [Convert]::ToHexString($bytes) | Set-Content $pw
 & "$bin/initdb.exe" -D $data -U migration_login --pwfile=$pw -A scram-sha-256 --encoding=UTF8 --locale=C
 if($LASTEXITCODE -ne 0){exit $LASTEXITCODE}
}
& "$bin/pg_ctl.exe" -D $data -l "$root/.tools/postgres.log" -o '-h 127.0.0.1 -p 55432' -w -t 45 start
exit $LASTEXITCODE
