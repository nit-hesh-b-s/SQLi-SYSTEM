"""Repeatable lineage loading through migration credentials, never runtime grants."""

import csv
import json
import os
from pathlib import Path
import psycopg
import hashlib
from psycopg.types.json import Jsonb


def load_manifest(conn):
    records = list(csv.DictReader(Path("data/manifest.csv").open(encoding="utf-8")))
    for source in sorted({r["source_id"] for r in records}):
        rows = [r for r in records if r["source_id"] == source]
        r = next((r for r in rows if r["status"] == "ACQUIRED"), rows[0])
        statuses = {x["status"] for x in rows}
        status = "PARTIAL" if len(statuses) > 1 else r["status"]
        conn.execute(
            """insert into data_sources(source_id,name,url,retrieved_at,archive_name,file_name,size_bytes,sha256,licence,label_mapping,status)
        values(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) on conflict(source_id) do update set
        name=excluded.name,url=excluded.url,retrieved_at=excluded.retrieved_at,archive_name=excluded.archive_name,
        file_name=excluded.file_name,size_bytes=excluded.size_bytes,sha256=excluded.sha256,licence=excluded.licence,
        label_mapping=excluded.label_mapping,status=excluded.status""",
            (
                source,
                r["name"],
                r["url"],
                r["retrieved_at"] or None,
                r["archive_name"],
                r["file_name"],
                int(r["size_bytes"]) if r["size_bytes"] else None,
                r["sha256"] or None,
                r["licence"],
                Jsonb(json.loads(r["label_mapping"])),
                status,
            ),
        )
        profile = Path(f"reports/data/profiles/{source}.json")
        if profile.exists():
            conn.execute(
                "update data_sources set profile=%s where source_id=%s",
                (Jsonb(json.loads(profile.read_text())), source),
            )


def load(frame):
    from ml.preprocess import exact_key

    with psycopg.connect(os.environ["MIGRATION_DATABASE_URL"]) as conn:
        load_manifest(conn)
        conn.execute(
            "create temporary table incoming_samples (like labelled_samples including defaults) on commit drop"
        )
        with conn.cursor().copy(
            "copy incoming_samples (sample_id,source_id,payload,payload_hash,label_orig,is_sqli,group_id,split,category,row_id) from stdin"
        ) as copy:
            for row in frame.to_dict("records"):
                sample = exact_key(row["source_id"] + ":" + row["row_id"])
                copy.write_row(
                    (
                        sample,
                        row["source_id"],
                        row["payload"],
                        row["payload_hash"],
                        row["label_orig"],
                        int(row["is_sqli"]),
                        row["group_id"],
                        row["split"],
                        row["category"],
                        row["row_id"],
                    )
                )
        conn.execute("""insert into labelled_samples select * from incoming_samples on conflict(sample_id)
                     do update set split=excluded.split,group_id=excluded.group_id""")
        actual = conn.execute(
            "select count(*) from labelled_samples l join incoming_samples i using(sample_id) where l.payload_hash=i.payload_hash and l.split=i.split"
        ).fetchone()[0]
        assert actual == len(frame), (actual, len(frame))
        fingerprint = hashlib.sha256(Path("data/processed/samples.parquet").read_bytes()).hexdigest()
        conn.execute(
            "insert into dataset_snapshots(data_hash,sample_count) values(%s,%s) on conflict do nothing",
            (fingerprint, len(frame)),
        )
        conn.execute(
            """insert into sample_snapshot_members(data_hash,sample_id,split,group_id)
                      select %s,sample_id,split,group_id from incoming_samples on conflict do nothing""",
            (fingerprint,),
        )
        members = conn.execute(
            "select count(*) from sample_snapshot_members where data_hash=%s", (fingerprint,)
        ).fetchone()[0]
        assert members == len(frame), (members, len(frame))
        conn.execute(
            "insert into active_dataset(singleton,data_hash) values(true,%s) on conflict(singleton) do update set data_hash=excluded.data_hash",
            (fingerprint,),
        )
    print(f"Loaded {len(frame)} samples; database count matches")


if __name__ == "__main__":
    with psycopg.connect(os.environ["MIGRATION_DATABASE_URL"]) as conn:
        load_manifest(conn)
    print("Source manifest registered in PostgreSQL")
