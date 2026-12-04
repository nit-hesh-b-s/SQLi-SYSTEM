# Correlation rule

Candidate key = endpoint | source HMAC | account key (if present) | floor(epoch(request.ts)/900). It uses fixed 15-minute UTC epoch buckets, not a sliding window; boundary events can form separate incidents. All inputs are derived from the persisted request. The correlator initially assigns synthetic demo incidents to active analyst alice. It creates the incident and junction inside the event transaction and serializes races with pg_advisory_xact_lock plus unique(correlation_key). Repeated requests sharing the same UUID return the original detection only when their request hash matches; reuse with changed input is HTTP 409.

This is a deterministic grouping hypothesis, not attribution of an attacker. Hash collisions are cryptographically unlikely, while advisory-lock collisions only cause extra waiting. No client may choose the correlation key, assignee or run mode. Assignment workflows beyond the fixed synthetic demo are a documented limitation.
