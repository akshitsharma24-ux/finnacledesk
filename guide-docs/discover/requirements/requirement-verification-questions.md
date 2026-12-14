# Module 5: Requirements Verification Questions

## Question 1: Token validation order
When validating a token in `check_token()`, should we:
- **A. Check the signature first, then form, then expiry** *(Recommended)*
- B. Check form first, then signature, then expiry
- C. Check expiry first to fail fast on old links
- D. Other (please describe)

**Reason:** Checking signature first provides constant-time behavior for all invalid tokens, making timing attacks harder. However, checking form first avoids unnecessary HMAC computation on malformed input.

**Recommendation:** Option B is better - validate the token's structure first (cheap), then verify the signature (expensive cryptographic operation), then check expiry. This avoids wasting CPU on obviously malformed tokens.

[Answer]:B

---

## Question 2: Empty or whitespace-only tokens
When `check_token()` receives an empty string, None, or only whitespace, should we:
- **A. Return ("invalid", "", "") immediately** *(Recommended)*
- B. Let the parsing code handle it and fail naturally
- C. Raise an exception
- D. Other (please describe)

**Reason:** The tests show that empty strings and nonsense should return `("invalid", "", "")`. Early validation makes the code clearer and faster.

[Answer]:A

---

## Question 3: Case sensitivity in the signature
The token format specifies 64 lowercase hex characters. Should `check_token()`:
- **A. Accept only lowercase hex in the signature** *(Recommended)*
- B. Accept both uppercase and lowercase (normalize before comparing)
- C. Reject any uppercase characters as invalid form
- D. Other (please describe)

**Reason:** The docstring says "64 lower-case hexadecimal characters" and `sign()` must produce lowercase. Accepting uppercase would allow multiple valid representations of the same token.

[Answer]:A

---

## Question 4: Validation of claim_id format
The docstring says "claim IDs look like EXP-0035". Should we:
- **A. Validate with pattern `^EXP-\d+$`** *(Recommended)*
- B. Only check that it's non-empty
- C. Check it starts with "EXP-" but allow any suffix
- D. Other (please describe)

**Reason:** The test file uses `EXP-0035` and `EXP-0036`, showing the expected format. Strict validation catches corrupted tokens.

[Answer]:A

---

## Question 5: Validation of expiry timestamp
The expiry is "seconds since 1970, UTC". Should we:
- **A. Accept 1-12 digit integers (until year 2286)** *(Recommended)*
- B. Accept any positive integer
- C. Also validate that the timestamp is reasonable (not in distant past/future)
- D. Other (please describe)

**Reason:** The docstring says "the expiry is digits" and the test pattern shows `\d{1,12}`. This matches Unix timestamps for the foreseeable future.

[Answer]:A

---

## Question 6: Decision values
The decision must be "approve" or "reject". Should we:
- **A. Accept only exactly "approve" or "reject"** *(Recommended)*
- B. Accept case-insensitive versions (Approve, APPROVE)
- C. Accept abbreviated forms (app, rej)
- D. Other (please describe)

**Reason:** The TOKEN_PATTERN in `approvals.py` and all tests use lowercase "approve" and "reject" only. The status becomes "approved" or "rejected" but the decision in the token is "approve" or "reject".

[Answer]:A
---

## Assumptions

1. **HMAC encoding:** The payload for HMAC-SHA256 will be encoded as UTF-8 bytes before hashing.

2. **Signature comparison:** We'll use `hmac.compare_digest()` as required, which works with strings in Python 3.

3. **Database atomicity:** The guarded UPDATE in `record_decision()` relies on SQLite's row-level locking to prevent race conditions when two requests arrive simultaneously.

4. **Token parsing:** We'll split the token on "." and validate that we get exactly 4 parts before processing them.

5. **Return values:** For invalid tokens, we return `("invalid", "", "")` as shown in the test. For expired tokens, we still return the claim_id and decision: `("expired", claim_id, decision)`.

6. **No logging:** The functions won't log anything; `approvals.py` handles logging after calling these functions.
