import uuid


def test_active_dataset_count_and_historical_split_preserved(db):
    identifier = uuid.uuid4().hex
    try:
        db.execute(
            """insert into labelled_samples(sample_id,source_id,payload,payload_hash,label_orig,is_sqli,group_id,split,category,row_id)
          values(%s,'D8','synthetic fixture',%s,'0',0,%s,'train','benign',%s)""",
            (identifier, identifier, identifier, identifier),
        )
        for name, split in [("before", "train"), ("after", "test")]:
            fingerprint = identifier + name
            db.execute("insert into dataset_snapshots(data_hash,sample_count) values(%s,1)", (fingerprint,))
            db.execute(
                "insert into sample_snapshot_members values(%s,%s,%s,%s)",
                (fingerprint, identifier, split, identifier),
            )
        db.execute("update labelled_samples set split='test' where sample_id=%s", (identifier,))
        db.execute(
            "insert into active_dataset values(true,%s) on conflict(singleton) do update set data_hash=excluded.data_hash",
            (identifier + "after",),
        )
        assert (
            db.execute(
                "select split from sample_snapshot_members where data_hash=%s", (identifier + "before",)
            ).fetchone()[0]
            == "train"
        )
        assert (
            db.execute(
                "select sum(n) from v_dataset_split_summary where source_id='D8' and split='test'"
            ).fetchone()[0]
            == 1
        )
    finally:
        db.rollback()  # Preserve the real active snapshot, even on the reusable disposable DB.
