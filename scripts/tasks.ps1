param([ValidateSet('up','down','test','lint','db-reset','data','train','eval','demo')][string]$Task)
$ErrorActionPreference='Stop'
$python=Join-Path $PSScriptRoot '../.venv/Scripts/python.exe'
switch($Task) {
 'up' { & $python scripts/bootstrap.py; & $python scripts/prepare_docker.py; & $python -m scripts.docker compose up -d --wait --wait-timeout 180 }
 'down' { & $python -m scripts.docker compose down }
 'test' { & $python scripts/with_env.py $python -m pytest -q }
 'lint' { & $python -m ruff check . }
 'db-reset' { & $python -m scripts.test_environment }
 'data' { & $python scripts/with_env.py $python -m dvc repro }
 'train' { & $python scripts/with_env.py $python -m ml.train }
 'eval' { & $python scripts/with_env.py $python -m ml.evaluate }
 'demo' { & $python scripts/with_docker_env.py $python -m scripts.demo_simulation }
}
exit $LASTEXITCODE
