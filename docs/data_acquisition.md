# Acquisition, provenance and eligibility

Original D1/D2 were recovered using official kagglehub/kagglesdk clients after obsolete REST endpoints returned 404. No identifiers were redefined. data/manifest.csv records URL/version/retrieval time/file size/SHA-256/licence/status; reports/data/history retains old manifests and publisher metadata. reports/data/source_file_profiles.json measures original schemas, nulls, class distributions and malformed variants without publishing payload rows. PostgreSQL data_sources stores source profiles; manifest retains per-file facts.

| ID | Acquisition | Measured schema and eligibility |
|---|---|---|
| D1 | Official Kaggle sajid576/sql-injection-dataset v1 | Modified_SQL_Dataset.csv, 30,919 Query/Label rows, 19,537 benign / 11,382 SQLi. Primary only; UNKNOWN licence. |
| D2 | Official Kaggle syedsaqlainhussain/sql-injection-dataset v5 | SQLiV3.csv, 30,919 rows, four columns including unnamed extras. UTF-16 sqli.csv/sqliv2.csv also acquired/profiled. Only canonical V3 eligible; ambiguous schema/labels quarantined with row IDs. UNKNOWN licence. |
| D3 | Pinned nidnogg/sqliv5-dataset revision in manifest | V5 40,530 payloads, 21,013 SQLi / 19,517 valid; MIT. V5-minus-V3 strings are candidate mutations; generation history unproven. Adversarial only. Malformed unused CSV variants retained. |
| D4 | Pinned msudol/Web-Application-Attack-Datasets mirror | OriginalDataSets/csic_2010 raw normalTrafficTraining.txt, normalTrafficTest.txt, anomalousTrafficTest.txt and attribution README. UNKNOWN licence. Original encoded parameter values preserved. Only explicit SQLi structural evidence labels anomalies SQLi; other attacks excluded. |
| D5 | OPTIONAL unavailable | Exact IEEE source/account/licence unavailable; no invented 244k count. |
| D6 | Official Mendeley mmc4sdmnrc v2 public files API | SQLI_Dataset.csv, 47,463 rows/19 numeric feature and label columns, CC BY 4.0. Publisher SHA 47c62d0e4feddaa56132ce459cf5bbc8d170427212b01208ab784fce0d21ed03 verified. No text, excluded from text model. |
| D7 | Pinned PayloadsAllTheThings SQLi subset | README/PostgreSQL reference documents; MIT from the pinned LICENSE. Automatically section-tagged local examples are reference coverage only, not a main benchmark. |
| D8 | Local fixed generator and API/lab demo | Nine SYNTHETIC fixture rows; live demo ten events with repeated tautology. Labels come from generator. No sqlmap execution. |

All raw bytes remain ignored under data/raw, checksum verified and read-only. raw_sources.dvc restores authorized local original bytes without repository .git directories; bounded restorer rejects differing existing files. No data/model/cache publication or remote exists.

D1/D2 queues contain 100 examples/class/source, redacted text, source row IDs, automatic rule label and human PENDING status. Actual human count zero; verified label-error rate unavailable. reports/data/profiles records automatic disagreement separately. No SQL punctuation is stripped from stored payloads; decoded copies are separate. Conflicting labels/schema quarantines are traceable; raw-bearing drop/overlap lists are ignored.

Primary final split: 21,631 train / 4,635 validation / 4,635 test (70/15/15 to integer rounding), grouped by SQL template. Zero exact/template overlap. Final processed rows: D1 30,901; D2 1; D3 9,185; D4 26,618 = 66,705. No held-out source selects parameters.

Publisher/source links and exact revisions are in the manifest. Relevant pages: [D1](https://www.kaggle.com/datasets/sajid576/sql-injection-dataset), [D2](https://www.kaggle.com/datasets/syedsaqlainhussain/sql-injection-dataset), [D3](https://github.com/nidnogg/sqliv5-dataset), [D4 mirror](https://github.com/msudol/Web-Application-Attack-Datasets), [D6](https://data.mendeley.com/datasets/mmc4sdmnrc/2), [D7](https://github.com/swisskyrepo/PayloadsAllTheThings). Raw acquisition commands are retained in phase_3 evidence.
