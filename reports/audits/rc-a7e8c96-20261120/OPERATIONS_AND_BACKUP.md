# Frozen release operations and rights-filtered backup

All commands assume the existing workspace and .venv, Ubuntu WSL Docker engine and retained project containers/volume. No install, rebuild, migration, reset, training, re-evaluation, replay or publication is necessary for this RC audit. Existing services were already running; they were left running. Source Git HEAD/tag remain unchanged. Token values are intentionally absent.

## Inspect and start existing normal containers

```powershell
.venv/Scripts/python.exe -m scripts.docker compose ps -a
```

If a normal container is stopped, start only that existing container. Start PostgreSQL first and wait for healthy before starting API/dashboard:

```powershell
.venv/Scripts/python.exe -m scripts.docker start sqli-continuation-postgres-1
.venv/Scripts/python.exe -m scripts.docker inspect --format '{{.State.Health.Status}}' sqli-continuation-postgres-1
.venv/Scripts/python.exe -m scripts.docker start sqli-continuation-api-1 sqli-continuation-dashboard-1
Invoke-RestMethod http://127.0.0.1:8004/health
(Invoke-WebRequest http://127.0.0.1:8504/_stcore/health).StatusCode
```

The audit used no start operation because all three were already healthy. Do not use a blanket `compose up --build` to refresh this frozen candidate: it can rebuild/recreate containers and rerun the owner initializer. `model_registry` performs additive upgrades/data registration when invoked; it is not a runtime API identity. The checked cold-start evidence is historical, not a new cold-start performed by this audit.

URLs: API health http://127.0.0.1:8004/health; Swagger http://127.0.0.1:8004/docs; dashboard http://127.0.0.1:8504; PostgreSQL loopback55434. Native PostgreSQL fallback55432 is preserved. Do not start the vulnerable lab; its two containers must remain stopped. If they are found running, this instruction authorizes stopping just those two:

```powershell
.venv/Scripts/python.exe -m scripts.docker stop sqli-continuation-vuln_lab-1 sqli-continuation-lab_postgres-1
```

To stop normal application containers deliberately, preserve volumes and container identities:

```powershell
.venv/Scripts/python.exe -m scripts.docker stop sqli-continuation-dashboard-1 sqli-continuation-api-1 sqli-continuation-postgres-1
```

No down-with-volumes, prune, db-reset, data/DVC repro, train, eval, demo_simulation, provision-test-environment, migration, initializer, pull, build, commit/tag rewrite, push or publish command belongs in this frozen rehearsal.

## Read-only verification commands

```powershell
.venv/Scripts/python.exe -m scripts.verify_package
.venv/Scripts/python.exe -m pip check
.venv/Scripts/python.exe -m ruff check .
.venv/Scripts/python.exe scripts/with_docker_env.py .venv/Scripts/python.exe -c 'import os,httpx; r=httpx.get("http://127.0.0.1:8004/api/status",headers={"Authorization":"Bearer "+os.environ["ANALYST_TOKEN"]}); print(r.status_code,r.json())'
```

This audit ran91 live HTTP checks without successful application writes. Existing write-success/rollback/concurrency/model-fit evidence is checked by hash, not re-executed. Avoid running verify_final.py merely to create a new audit: it writes a fixed historical evidence path. Use the new audit files in this folder as the current receipt.

## What the release manifest means

release_manifest.json inventories the frozen commit, hashes, runtime image identity, excluded material and a first-party source/new-audit backup allowlist. It is not a public distribution licence, signed release, model/data archive, Git bundle or permission to publish. The repository has no explicit top-level project distribution licence. This audit grants none. Public release still requires owner authorization and any necessary rights review.

Excluded: actual .env/Kaggle/DB credentials, .tools/.venv/dependency runtimes/.git, raw/interim/processed data, model binaries, local DVC cache/source ZIPs, vendor/reference material, review queues, FP/FN dataset examples, broad payload-bearing historical reports and database volumes. D1/D2/D4 licences remain UNKNOWN. Even MIT/CC-BY raw sources are omitted from this minimal source/audit backup; known licences are not silently changed to UNKNOWN. Aggregate numerical facts and owner-controlled synthetic demo evidence are distinct from publishing source records.

## Selective local source/audit backup

Create a new ignored local folder and copy only the manifest's allowlisted paths. No archive was created by this audit. Never zip the entire workspace or use a full git archive/bundle without review: committed historical reports include extracted dataset examples.

```powershell
$auditRoot = Join-Path (Get-Location).Path 'reports/audits/rc-a7e8c96-20261120'
$manifest = Get-Content -Raw (Join-Path $auditRoot 'release_manifest.json') | ConvertFrom-Json
$backupRoot = Join-Path (Get-Location).Path ('.tools/backups/rc-a7e8c96-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
New-Item -ItemType Directory -Path $backupRoot -ErrorAction Stop | Out-Null
foreach ($entry in $manifest.included_files) {
    $sourcePath = Join-Path (Get-Location).Path $entry.path
    $backupPath = Join-Path $backupRoot $entry.path
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $backupPath) | Out-Null
    Copy-Item -LiteralPath $sourcePath -Destination $backupPath -ErrorAction Stop
    if ((Get-FileHash -LiteralPath $backupPath -Algorithm SHA256).Hash.ToLowerInvariant() -ne $entry.sha256) {
        throw ('Backup checksum mismatch: ' + $entry.path)
    }
}
Copy-Item -LiteralPath (Join-Path $auditRoot 'release_manifest.json') -Destination $backupRoot
```

Keep an owner-approved offline copy in a controlled location. The allowlist intentionally does not preserve credentials or training/model payloads. A source-only backup cannot by itself restore the hybrid artifact or original sample tables; retained authorized local artifacts remain separate and were not redistributed. Do not represent this as a complete training-data disaster-recovery archive.

## Schema and curated synthetic application-data backup instructions

No database dump was executed. Schema-only backup avoids all records and global-role passwords:

```powershell
New-Item -ItemType Directory -Force -Path .tools/backups | Out-Null
$backupStamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$schemaContainerPath = "/tmp/rc-schema-$backupStamp.sql"
$schemaBackupPath = ".tools/backups/rc-schema-$backupStamp.sql"
.venv/Scripts/python.exe -m scripts.docker compose exec -T postgres pg_dump --username=migration_login --dbname=sqli --schema-only --no-owner --no-acl "--file=$schemaContainerPath"
.venv/Scripts/python.exe -m scripts.docker cp ("sqli-continuation-postgres-1:" + $schemaContainerPath) $schemaBackupPath
```

For an owner-controlled partial operational-data backup, only after confirming the current runtime rows are still the known synthetic fixtures and no new sensitive/uncleared records were entered:

```powershell
New-Item -ItemType Directory -Force -Path .tools/backups | Out-Null
$backupStamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$dataContainerPath = "/tmp/rc-owned-data-no-training-$backupStamp.dump"
$dataBackupPath = ".tools/backups/rc-owned-data-no-training-$backupStamp.dump"
.venv/Scripts/python.exe -m scripts.docker compose exec -T postgres pg_dump --username=migration_login --dbname=sqli --format=custom --no-owner --no-acl --exclude-table-data=public.labelled_samples --exclude-table-data=public.sample_snapshot_members "--file=$dataContainerPath"
.venv/Scripts/python.exe -m scripts.docker cp ("sqli-continuation-postgres-1:" + $dataContainerPath) $dataBackupPath
Get-FileHash -LiteralPath $dataBackupPath -Algorithm SHA256
```

This excludes dataset records and their membership links, preserves synthetic runtime evidence plus aggregate model/source metadata, and contains no PostgreSQL global-role password dump. It is a deliberately partial data backup; active-split views cannot reproduce sample counts until authorized local data is restored. Full model/cache/data backup is outside this rights-filtered export. Never include .env or run pg_dumpall --globals-only into a shareable package.

Restore rehearsals, if later authorized, must target a newly named isolated database/container and ports. Do not run restore/clean/drop/schema loads against the current sqli database. Required restricted-role setup comes from the preserved SQL chain, with passwords managed privately. Record dump checksums and retain the original backup before a rehearsal. No restore is performed by this audit.
