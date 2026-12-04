"""One-shot owner job: additive upgrades and verified local lineage, never runtime identity."""

from pathlib import Path
import os
import psycopg

with psycopg.connect(os.environ["MIGRATION_DATABASE_URL"]) as conn:
    for path in sorted(Path("db/migrations").glob("*.sql")):
        conn.execute(path.read_text(), prepare=False)
if Path("models/metadata.json").exists() and Path("models/pipeline.joblib").exists():
    if Path("data/processed/samples.parquet").exists():
        import pandas as pd
        from ml.load_samples import load

        load(pd.read_parquet("data/processed/samples.parquet"))
    from ml.register import main

    main()
    print("Verified trained-model lineage ready")
else:
    print("No trained artifact supplied; seeded rules-only identity ready")
