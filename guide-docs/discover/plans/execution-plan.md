# Module 5: Execution Plan

## Files to Change
1. **links.py** - implement four functions: `sign()`, `make_token()`, `check_token()`, `record_decision()`

## Files NOT Changed
- `approvals.py` (given, calls our functions)
- `approval_pages.py` (given, web pages)
- `tests/test_module5.py` (given, locked tests)
- All other project files

## Implementation Order

### Step 1: Implement `sign()` function
Create HMAC-SHA256 signature using Python's `hmac.hmac()` with SHA-256:
- Encode the payload string as UTF-8 bytes
- Call `hmac.hmac(key, payload_bytes, 'sha256')` to get the digest
- Convert digest bytes to 64 lowercase hex characters using `.hexdigest()`
- Return the hex string

**Test coverage:** `test_the_signature_is_hmac_sha256_in_hex()` verifies exact signature for known input, different signatures for different inputs, and all characters are 0-9a-f.

### Step 2: Implement `make_token()` function
Build the token by joining parts and signing:
- Create payload string: `f"{claim_id}.{decision}.{expires_at}"`
- Call `sign(payload, key)` to get the signature
- Return: `f"{payload}.{signature}"`

**Test coverage:** `test_a_good_link_works()` verifies the token structure (4 parts, starts with claim_id and decision).

### Step 3: Implement `check_token()` function
Validate token structure, signature, and expiry:

1. Handle empty/None input → return `("invalid", "", "")`
2. Split token on "." → must have exactly 4 parts, else return `("invalid", "", "")`
3. Extract parts: `claim_id, decision, expiry_str, provided_sig = parts`
4. **Validate structure** (before signature check to maintain constant-time behavior):
   - Claim ID matches `^EXP-\d+$`
   - Decision is "approve" or "reject"
   - Expiry is 1-12 digits
   - Signature is exactly 64 lowercase hex characters
   - If any fail → return `("invalid", "", "")`
5. **Verify signature** using constant-time comparison:
   - Compute expected signature: `expected_sig = sign(f"{claim_id}.{decision}.{expiry_str}", key)`
   - Compare using `hmac.compare_digest(provided_sig, expected_sig)`
   - If mismatch → return `("invalid", "", "")`
6. **Check expiry**:
   - Parse expiry_str to int
   - If `now >= expiry` → return `("expired", claim_id, decision)`
7. Return `("ok", claim_id, decision)`

**Test coverage:**
- `test_a_changed_letter_is_refused()` - verifies any single character change fails
- `test_a_link_signed_with_another_key_is_refused()` - verifies wrong key fails
- `test_a_badly_formed_token_is_refused()` - verifies malformed tokens fail
- `test_an_expired_link_is_refused()` - verifies expiry boundary checking

### Step 4: Implement `record_decision()` function
Execute atomic "first click wins" UPDATE:
- Build SQL: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = 'manager_review'`
- Parameters: `(new_status, "manager", claim_id)`
- Execute the UPDATE
- Check `cursor.rowcount`: 1 means first click (return `True`), 0 means already decided (return `False`)
- Never call `commit()` or `rollback()`

**Test coverage:**
- `test_the_first_click_records_the_decision()` - verifies first click updates and returns True
- `test_a_second_click_changes_nothing()` - verifies second click returns False and leaves row unchanged
- `test_a_claim_that_is_not_waiting_is_never_changed()` - verifies non-waiting claims aren't touched

## Tests to Run
1. `uv run pytest tests/test_module5.py` - all 9 module tests must pass
2. `uv run pytest` - all previous module tests must still pass
3. `uv run check.py` - all quality checks must pass
4. Manual test: `uv run approvals.py list` - shows waiting claim with links
5. Manual test: `uv run approvals.py decide "<link>"` - records decision once, refuses second click

## What We Will NOT Do
- Modify any given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`)
- Add logging or print statements (the functions are pure utilities)
- Add extra validation beyond what the tests require
- Create additional features or abstractions
