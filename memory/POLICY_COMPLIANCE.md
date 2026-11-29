# YOUTUBE POLICY COMPLIANCE & SAFETY GUARDRAILS (Section 23)

1. **Inauthentic Content Prevention:**
   - `compile_longform.py` `--publish` is blocked unless `--allow-legacy-stitch` is passed explicitly (`weekly_compilations.yml` schedule disabled until original 16:9 educational commentary is added).
   - `upload_to_youtube.py` (`validate_ypp_compliance`) rejects duplicate titles, thin `<100` char descriptions, and consecutive `"Why You Should NEVER..."` openers.
2. **Synthetic Media Disclosures:**
   - `containsSyntheticMedia` is explicitly set per item (`true` for photorealistic AI scenes in `cloud_queue.json`, `false` for pure SVG B&W renders) and post-verified via `videos().list`.
   - `selfDeclaredMadeForKids` is always `False`.
3. **Medical & Safety Integrity:**
   - `audit_script()` rejects clinical jargon and unverified exaggerations; concepts in `studio_engine.py` attach authoritative science organizations (`NIH`, `CDC`, `NFPA`, `NASA`, etc.).
4. **Authentic Growth & Distribution:**
   - Zero bots, fake views/likes/subs, engagement exchanges, proxies, or VPN location spoofing (`Check runner location` in CI is diagnostic-only).
   - Channel ID verified (`UCEg6_uGfdPwTKVCsmWF23Sw`) and SHA-256 `uploads_ledger` prevents accidental duplicate inserts after network timeouts.
5. **Security & Secrets:**
   - `audit_security()` enforces `.gitignore` for `.env`, `token.json`, `client_secret.json`, `reports/`, `out/` and scans tracked code for accidental secret leaks.
