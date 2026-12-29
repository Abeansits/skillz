# Security & Auth Engineering — Nuance & Craft Levers

Use this file to turn a vague security/auth concern into the 2–4 real craft levers behind it. SKILL.md says when to fix, build or ask. Name the threat each lever addresses; security choices trade off risk, usability, and operational cost.

## Vague Ask → Concrete Craft Options

### "make it more secure"
- **Threat model / blast-radius audit** — list assets, entry points, and what an attacker gains from each compromise; pick controls for the highest-impact paths instead of adding generic hardening.
- **Least-privilege scoped tokens vs broad admin keys** — issue credentials limited to the specific actions and resources a caller needs, so a leaked key exposes little.
- **Server-side authorization checks (IDOR prevention)** — verify on the server that the caller may access the specific object ID in every request; hidden UI and unguessable IDs are not authorization.
- **Dependency & patch hygiene** — pin and update dependencies, and track known vulnerabilities; many breaches use known, unpatched issues.
- **Secure defaults** — deny by default, require TLS, disable unused endpoints/features; opt-in security gets skipped.

### "auth feels fragile / messy"
- **OAuth2 PKCE + short-lived access tokens + rotating refresh tokens** — PKCE protects the authorization code exchange (required for public clients like SPAs and mobile); short access-token lifetimes plus refresh-token rotation limit the damage of a stolen token and expose reuse.
- **OIDC for identity, OAuth2 for delegated access** — use OIDC ID tokens to know *who* the user is and OAuth2 access tokens for *what* a client may do; conflating them causes identity checks on the wrong token.
- **Validate tokens fully** — check signature, issuer, audience, expiry, and algorithm on every request; accepting unsigned or wrong-audience tokens breaks auth silently.
- **Server-side sessions vs bearer tokens** — sessions in HttpOnly cookies are easy to revoke; stateless bearer tokens scale across services but need short lifetimes or a revocation list.
- **Centralize auth in middleware** — enforce authentication/authorization in one layer instead of per-route checks that drift or get forgotten.

### "worried about data leaks"
- **Tenant isolation (RLS / explicit tenant-id predicates)** — enforce tenant scoping in the database (row-level security) or in every query predicate, so a missing filter can't expose another tenant's rows.
- **Secret hygiene (env/vault injection, redaction, rotation)** — inject secrets at runtime from a vault or environment, redact them from logs and errors, and rotate on a schedule and after exposure.
- **Encryption in transit and at rest** — TLS everywhere, including internal service traffic; encrypt storage and backups, and manage keys separately from data.
- **Data minimization & field-level protection** — collect and return only needed fields, mask or tokenize sensitive values, and avoid putting PII in URLs, logs, or analytics.
- **Egress & logging review** — check where data can leave (exports, third-party integrations, error reports) and who can read logs.

### "lock down this API"
- **Rate limiting + abuse throttling** — per-key/per-IP/per-account limits (token bucket or sliding window), stricter on login and expensive endpoints; return 429 with retry hints.
- **SSRF allowlists / egress controls** — when the server fetches user-supplied URLs, allowlist destinations, block private/link-local ranges and redirects, and restrict outbound network access.
- **Input validation & strict schemas** — validate types, sizes, and formats at the boundary; reject unknown fields and oversized payloads.
- **Scoped API keys / OAuth scopes** — separate read vs write scopes and per-integration keys so one integration's compromise doesn't grant everything.
- **Consistent error responses** — avoid leaking stack traces, internal hostnames, or whether an account exists through different errors.

### "is this safe to ship?"
- **Threat model review of the change** — walk through new entry points, trust boundaries, and data flows introduced by the diff.
- **Authorization test coverage** — add tests that a user cannot read or modify another user's/tenant's objects, including via direct IDs.
- **CSRF/SameSite cookies + CSP** — for cookie-based sessions, set SameSite (Lax/Strict) and use CSRF tokens on state-changing requests; add a Content Security Policy to limit injected script.
- **Secrets scan & config review** — check the diff and history for committed keys, debug endpoints, permissive CORS (`*` with credentials), and verbose error output.
- **Rollback & incident plan** — know how to disable the feature, rotate credentials, and audit access if something goes wrong.

### "login / sessions keep breaking" / "users get logged out or stuck"
- **Token expiry & refresh timing** — refresh shortly before access-token expiry with a single in-flight refresh; parallel refreshes with rotation can trigger reuse detection and revoke the session.
- **Refresh-token reuse detection** — if a rotated refresh token is presented again, revoke the whole token family; protects against theft but logs users out when clients refresh carelessly.
- **Clock skew tolerance** — allow a small leeway (e.g. 30–60 s) on `exp`/`nbf` checks; unsynced clocks cause intermittent "token not yet valid/expired" failures.
- **Cookie attributes (Domain, Path, Secure, SameSite)** — mismatched domain/path or SameSite=Strict on cross-site redirects drops sessions; check attributes before blaming the auth logic.
- **Redirect URI allowlist (exact match)** — register exact callback URLs; loose matching breaks flows or opens redirect-based token theft.

### "secrets management is a mess"
- **Short-lived / dynamic credentials** — issue credentials on demand with TTLs (workload identity, vault-issued DB creds) instead of long-lived static keys.
- **Secret scanning + pre-commit hooks** — detect committed keys before they land, and treat any committed secret as compromised and rotate it.
- **Rotation without downtime** — support two valid credentials during rotation (overlap window) so rotating doesn't break running services.
- **Per-environment & per-service secrets** — separate secrets by environment and service so a dev leak or one service compromise doesn't expose production.

## High-Leverage Vocabulary Quick Reference
- **Authentication vs authorization (authn vs authz)** — proving identity vs deciding what that identity may do; bugs often mix them up.
- **Confused deputy** — a privileged service tricked into using its authority on behalf of a less-privileged caller.
- **Token audience (`aud`) & issuer (`iss`)** — claims binding a token to its intended recipient and issuer; skipping checks allows token reuse across services.
- **Step-up authentication / MFA** — require a stronger factor for sensitive actions even within an active session.
- **Fail closed** — when an auth check errors or times out, deny rather than allow.
- **Defense in depth** — layer independent controls so one failure doesn't expose the asset.
- **Supply-chain security** — integrity of dependencies, build pipelines, and artifacts (lockfiles, signing, provenance).
- **Security headers** — HSTS, `X-Content-Type-Options`, frame-ancestors/`X-Frame-Options`; cheap browser-side hardening.
- **Audit logging** — tamper-resistant records of who did what to which resource; needed to detect and investigate misuse.

## Anti-Patterns to Catch
- Treating "more secure" as adding a login screen or encryption while object-level authorization (IDOR) and tenant isolation go unchecked.
- Checking permissions only in the frontend or relying on unguessable IDs instead of enforcing authorization on the server for every request.
- Storing long-lived tokens or secrets in localStorage, URLs, logs, or the repo, or using one broad admin key across services.
- Implementing custom crypto, token formats, or password hashing instead of vetted libraries and standard flows (PKCE, Argon2/bcrypt/scrypt).
- Blocking SSRF with a denylist of hostnames instead of an allowlist plus private-IP and redirect checks, which DNS rebinding and redirects bypass.
