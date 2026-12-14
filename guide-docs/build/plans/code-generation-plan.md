# Module 5: Code Generation Plan

## Step 1: Import required modules
- [x] Add imports at the top of `links.py`: `import hmac`, `import hashlib`, `import re`

## Step 2: Implement `sign()` function
- [x] Remove the `raise NotImplementedError` line
- [x] Encode the payload string to UTF-8 bytes: `payload_bytes = payload.encode('utf-8')`
- [x] Create HMAC-SHA256: `digest = hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return hex string: `return digest.hexdigest()`

## Step 3: Implement `make_token()` function
- [x] Remove the `raise NotImplementedError` line
- [x] Build payload from first three parts: `payload = f"{claim_id}.{decision}.{expires_at}"`
- [x] Generate signature: `signature = sign(payload, key)`
- [x] Return complete token: `return f"{payload}.{signature}"`

## Step 4: Implement `check_token()` function - Part 1: Initial validation
- [x] Remove the `raise NotImplementedError` line
- [x] Handle empty/None input: `if not token or not token.strip(): return ("invalid", "", "")`
- [x] Strip whitespace: `token = token.strip()`
- [x] Split token: `parts = token.split(".")`
- [x] Check part count: `if len(parts) != 4: return ("invalid", "", "")`
- [x] Extract parts: `claim_id, decision, expiry_str, provided_sig = parts`

## Step 5: Implement `check_token()` function - Part 2: Structure validation
- [x] Validate claim_id pattern: `if not re.match(r'^EXP-\d+$', claim_id): return ("invalid", "", "")`
- [x] Validate decision: `if decision not in ("approve", "reject"): return ("invalid", "", "")`
- [x] Validate expiry format: `if not re.match(r'^\d{1,12}$', expiry_str): return ("invalid", "", "")`
- [x] Validate signature format: `if not re.match(r'^[0-9a-f]{64}$', provided_sig): return ("invalid", "", "")`

## Step 6: Implement `check_token()` function - Part 3: Signature verification
- [x] Build payload from token parts: `payload = f"{claim_id}.{decision}.{expiry_str}"`
- [x] Compute expected signature: `expected_sig = sign(payload, key)`
- [x] Compare signatures using constant-time method: `if not hmac.compare_digest(provided_sig, expected_sig): return ("invalid", "", "")`

## Step 7: Implement `check_token()` function - Part 4: Expiry check
- [x] Parse expiry to int: `expires_at = int(expiry_str)`
- [x] Check if expired: `if now >= expires_at: return ("expired", claim_id, decision)`
- [x] Return success: `return ("ok", claim_id, decision)`

## Step 8: Implement `record_decision()` function
- [x] Remove the `raise NotImplementedError` line
- [x] Build SQL UPDATE statement: `sql = "UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = 'manager_review'"`
- [x] Execute with parameters: `cursor = conn.execute(sql, (new_status, "manager", claim_id))`
- [x] Check row count and return: `return cursor.rowcount == 1`

## Step 9: Run tests
- [x] Run module tests: `uv run pytest tests/test_module5.py`
- [x] Verify all 9 tests pass
- [x] Run all project tests: `uv run pytest`
- [x] Verify all previous tests still pass

## Step 10: Run quality checks
- [x] Run linter: `uv run check.py`
- [x] Verify all checks pass

## Step 11: Manual integration test
- [x] Run `uv run approvals.py list` to see waiting claims with links
- [x] Copy an Approve link
- [x] Run `uv run approvals.py decide "<link>"` to record decision
- [x] Run the same command again to verify "already recorded" message
