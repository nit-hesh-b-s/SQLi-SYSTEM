# Threat scope and trust boundaries

The sole measured threat is controlled SQL injection. Browser/API payloads and retrieved evidence are untrusted; they cannot supply database roles, arbitrary SQL, analyst identity, labels or server run mode. The detector is supplemental. Bound parameters and least-privilege PostgreSQL logins protect query structure regardless of detector output. Owner credentials are restricted to migrations, provenance registration and disposable experiments.

Tokens authenticate three local service principals; analyst alice and admin use separate database logins. principal_map resolves session_user, which an ordinary GUC cannot spoof. FORCE RLS protects incidents; incident/investigator definer views also explicitly filter authenticated login. App logins cannot directly append arbitrary audit events, alter schema, delete evidence, or choose incident assignment. Trigger functions use a fixed search_path; public schema CREATE and function execution defaults are revoked.

The demo uses HMAC pseudonyms, bounded/redacted payload values and no full HTTP bodies. Access tokens are local environment values and never stored in PostgreSQL. Trusted local joblib artifacts require an independently configured SHA-256; arbitrary downloaded pickles are unsupported. The optional lab has a separate DB/reader, loopback binding, an internal-only Docker network, explicit flag/profile, fixed payload allowlist and no sensitive fixture rows. It remains disabled by default.

Out of scope: credential attacks, phishing, malware, denial of service and generic HTTP anomalies. A SQLi decision is not proof of data theft. D4 anomalous labels must not be relabelled wholesale as SQLi. This local academic system is not a production authentication or multi-tenant identity provider.
