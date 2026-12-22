# Index — 2026-12-23 DID lifecycle

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`.
Every claim in REPORT.md maps to a pinned citation or a harness case.
Literal-table cases are self-consistency guards labelled
documented-only; citations are source truth for those values
(`harness/model.py`, output in `logs/harness.json` / `logs/harness.log`).
DID.cpp/.h, Transactor.h/.cpp, DeleteAccount.cpp =
`src/xrpld/app/tx/detail/<name>`; Indexes.cpp =
`src/libxrpl/protocol/Indexes.cpp`; LedgerEntry.cpp =
`src/xrpld/rpc/handlers/LedgerEntry.cpp`; Protocol.h, TER.h,
TxFlags.h, Fees.h = `include/xrpl/protocol/<name>`;
transactions.macro, ledger_entries.macro, features.macro,
sfields.macro = `include/xrpl/protocol/detail/<name>`.

| Claim | Source / case | Label |
|---|---|---|
| Two tx types 49/50, delegatable, featureDID, fields (S1) | transactions.macro:643-658 (transcribed literals) | documented-only |
| featureDID + fixEmptyDID DefaultYes (S1) | features.macro:76,82 | documented-only |
| Entry ltDID 0x0049 required/optional, no soeDEFAULT (S1) | ledger_entries.macro:80-88; entry_shape_documented | documented-only |
| Bounds 256/256/256, sfData attestation naming (S1) | Protocol.h:226,229,232; DID.cpp:63-65; bounds_and_type_constants | documented-only |
| Field VL codes 5/26/27 (S1) | sfields.macro:293,315,316; field_type_codes_documented | documented-only |
| Keylet namespace 'I', account-only input (S1) | Indexes.cpp:91,521-525; keylet_inputs_documented | documented-only |
| Generic gate order, temDISABLED first (S1) | Transactor.h:410-435; amendment_gate_and_preflight_order | verified |
| No checkExtraFeatures/flags override, extra_ok hypothetical (S1) | DID.h:27-69; Transactor.h:375-379; amendment_gate_and_preflight_order | verified |
| Flag mask tfUniversalMask, temINVALID_FLAG (S1) | TxFlags.h:60-63; Transactor.cpp:87-93,303-305; flag_values | verified |
| Preflight none-present temEMPTY_DID, presence matrix (S2) | DID.cpp:48-50; preflight_presence_matrix | verified |
| Preflight all-present-empty temEMPTY_DID (S2) | DID.cpp:52-55; preflight_all_present_empty | verified |
| Single/pair present-empty passes preflight (S2) | DID.cpp:48-55; preflight_single_or_pair_empty_passes | verified |
| Length >256 temMALFORMED, 256 passes, per field (S2) | DID.cpp:57-66; preflight_length_boundaries_uri, preflight_length_boundaries_document, preflight_length_boundaries_data | verified |
| Emptiness before length, combos (S2) | DID.cpp:45-69; preflight_length_order_and_combos | verified |
| Create copies present-nonempty only, skips empty (S3) | DID.cpp:143-153; create_single_field_each, create_all_fields_and_empty_skipped | verified |
| fixEmptyDID on: only-empty create tecEMPTY_DID (S3) | DID.cpp:154-160; create_only_empty_fix_enabled | verified |
| fixEmptyDID off: empty entry created, owner +1 (S3) | DID.cpp:154-162; create_only_empty_fix_disabled, lifecycle_empty_create_fix_toggle | verified |
| Reserve accountReserve(owner+1), equality passes (S3) | DID.cpp:82-89; Fees.h:49-53; create_reserve_exact_boundary, create_reserve_owner_count_scaling | verified |
| Create missing account tefINTERNAL, dir full tecDIR_FULL partial (S3) | DID.cpp:77-101; create_missing_account_and_dir_full | verified |
| fixEmpty check before reserve/account (S3) | DID.cpp:154-162; create_fix_empty_before_reserve | verified |
| Max-length create stored, 257 rejected (S3) | DID.cpp:63-66,146-153; create_max_length_fields | verified |
| Update partial/replace, absent unchanged (S4) | DID.cpp:115-130; update_partial_and_replace, update_absent_unchanged_and_no_reserve | verified |
| Update clear one of many, clear+set (S4) | DID.cpp:118-125; update_clear_one_of_many | verified |
| Update clear last field tecEMPTY_DID pre-state (S4) | DID.cpp:132-139; update_clear_last_field_tec_empty | verified |
| Update clear absent field no-op, clear absent+last (S4) | DID.cpp:115-137; update_clear_absent_field | verified |
| Update no reserve/owner change (S4) | DID.cpp:113-140; update_partial_and_replace, update_absent_unchanged_and_no_reserve | verified |
| Delete existing owner -1 erased, nonexistent tecNO_ENTRY (S5) | DID.cpp:171-179,202-207; delete_existing_and_nonexistent | verified |
| Delete dirRemove tefBAD_LEDGER, owner-missing tecINTERNAL partial (S5) | DID.cpp:188-200; delete_failure_paths | verified |
| Delete preflight always tesSUCCESS, generic gate still applies (S5) | DID.cpp:165-169; delete_preflight_always_success | verified |
| Lifecycle create/update/clear/delete/recreate (S3-S5) | DID.cpp:108-214; lifecycle_create_update_delete, lifecycle_delete_then_recreate | verified |
| ltDID non-obligation deleter for account deletion (S6) | DeleteAccount.cpp:149-159,215-216; account_delete_did_deletable | verified |
| Deletable count 1000 pass, 1001 tefTOO_BIG, obligation first (S6) | DeleteAccount.cpp:330-362; Protocol.h:69; account_delete_count_boundary | verified |
| `did` RPC selector wired via X-macro to parseDID (S6) | LedgerEntry.cpp:303-314,757-766; ledger_entries.macro:80; rpc_parse_did_documented | documented-only |
| No DID-specific invariant in non-test production code outside RPC helper (S6) | pinned-tree search ltDID/sfDIDDocument | documented-only |
| Exact TER values incl. tem/tec EMPTY_DID split (S7) | TER.h:87-353; exact_result_codes | documented-only |
| Constants digest | harness/model.py CONSTANTS; constants_canonical_sha256_full | verified |
