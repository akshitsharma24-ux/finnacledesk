# Module 5: Requirements - Signed Links and "First Click Wins"

## Goal
Implement four functions in `links.py` that create cryptographically signed approval links and enforce atomic "first click wins" logic, so managers can approve or reject expense claims through tamper-proof links where only the first decision is recorded even under concurrent access.

## Functional Requirements

### FR1: HMAC-SHA256 Signature Generation
`sign(payload: str, key: bytes) -> str` creates an HMAC-SHA256 signature of the payload using the secret key.
- Input: UTF-8 string payload and binary key
- Output: 64 lowercase hexadecimal characters
- Uses Python's `hmac` and `hashlib` modules
- **Test:** `test_the_signature_is_hmac_sha256_in_hex()` verifies exact signature for known input, different outputs for different payloads/keys, and all characters are hex.

### FR2: Token Construction
`make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str` builds a signed token.
- Format: `claim_id.decision.expires_at.signature`
- The signature is `sign()` applied to the first three parts joined by dots
- Example: `EXP-0035.approve.1795755245.c4cc7040...`
- **Test:** `test_a_good_link_works()` verifies the token has correct structure and validates successfully.

### FR3: Token Validation
`check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]` validates a token and returns `(outcome, claim_id, decision)`.

**Outcome values:**
- `"ok"`: token is valid and not expired
- `"invalid"`: wrong form, mismatched signature, or malformed parts
- `"expired"`: valid signature but `now >= expires_at`

**Validation rules:**
- Token must have exactly 4 dot-separated parts
- Claim ID matches pattern `EXP-\d+`
- Decision is exactly "approve" or "reject"
- Expiry is 1-12 digits (Unix timestamp)
- Signature is exactly 64 lowercase hex characters
- Signature verification uses `hmac.compare_digest()` for constant-time comparison (prevents timing attacks)
- For invalid tokens, return `("invalid", "", "")`
- For expired tokens, return `("expired", claim_id, decision)`

**Tests:**
- `test_a_changed_letter_is_refused()` verifies any character change invalidates the token
- `test_a_link_signed_with_another_key_is_refused()` verifies key mismatch fails
- `test_a_badly_formed_token_is_refused()` verifies malformed tokens return invalid
- `test_an_expired_link_is_refused()` verifies expiry boundary (at or after expiry time)

### FR4: Atomic Decision Recording
`record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool` records the manager's decision only if the claim is still waiting.

**Behavior:**
- Uses one SQL UPDATE with WHERE clause: `claim_id = ? AND status = 'manager_review'`
- Sets `status` to `new_status` (either "approved" or "rejected")
- Sets `decided_by` to "manager"
- Returns `True` if a row was updated (this click was first)
- Returns `False` if no row was updated (already decided or not waiting)
- Never commits; the caller owns the transaction

**Tests:**
- `test_the_first_click_records_the_decision()` verifies first click updates the row
- `test_a_second_click_changes_nothing()` verifies second click returns False and leaves the row unchanged
- `test_a_claim_that_is_not_waiting_is_never_changed()` verifies claims not in `manager_review` are never touched

## Guardrails

### G1: Tamper-Proof Links
**Risk:** An attacker could modify a link to approve a different claim or change the decision from reject to approve.

**Enforcement:** The HMAC-SHA256 signature covers `claim_id.decision.expires_at`, so changing any character breaks the signature. The signature is verified in constant time using `hmac.compare_digest()` to prevent timing attacks that could leak information about the correct signature.

**Test:** `test_a_changed_letter_is_refused()` changes one character in four different positions and verifies all are rejected.

### G2: No Timing Leaks
**Risk:** Using `==` for signature comparison would return faster when the first character differs versus when many characters match, allowing an attacker to guess the signature byte by byte.

**Enforcement:** `hmac.compare_digest()` compares every byte regardless of early mismatches, taking constant time.

**Code check:** Manual review of `check_token()` confirms `hmac.compare_digest()` usage, never `==`.

### G3: Race-Condition-Free "First Click Wins"
**Risk:** Two managers clicking approve and reject at the same millisecond could both read "status = manager_review" and both write, causing the second click to overwrite the first.

**Enforcement:** One UPDATE statement with `WHERE status = 'manager_review'` atomically checks and updates. SQLite's row-level locking ensures only one UPDATE succeeds. The row count tells us whether we won the race.

**Test:** `test_a_second_click_changes_nothing()` calls `record_decision()` twice and verifies the second returns False and the status stays unchanged.

### G4: Transaction Ownership
**Risk:** Committing inside `record_decision()` could leave the approval_requests table (in `approvals.py`) out of sync with the claims table.

**Enforcement:** `record_decision()` never calls `commit()` or `rollback()`. The caller (`approvals.decide()`) wraps it in a transaction that also updates `approval_requests`.

**Code check:** Manual review confirms no `commit()` or `rollback()` in `record_decision()`.

## Success Criteria
1. All tests in `tests/test_module5.py` pass
2. All previous module tests still pass
3. `uv run approvals.py list` shows approval links for a waiting claim
4. `uv run approvals.py decide "<link>"` records the decision once and refuses a second identical request
5. `uv run check.py` passes all quality checks
