#!/usr/bin/env python3
"""Offline postfiatd DID lifecycle model.

Pinned postfiatd 0085a1ff885d6a446369cf73a4430f75af22be55.
Tx types/fields: include/xrpl/protocol/detail/transactions.macro:
643-658 (ttDID_SET 49, ttDID_DELETE 50, both delegatable,
featureDID, noPriv; DIDSet sfDIDDocument/sfURI/sfData optional,
DIDDelete no fields). Features: features.macro:76 (fixEmptyDID,
Supported::yes, DefaultYes), 82 (DID, Supported::yes,
DefaultYes). Entry ltDID 0x0049: ledger_entries.macro:80-88
(sfAccount/sfOwnerNode/sfPreviousTxnID/sfPreviousTxnLgrSeq
required; sfDIDDocument/sfURI/sfData optional; no soeDEFAULT).
Bounds: Protocol.h:226 (maxDIDDocumentLength 256), 229
(maxDIDURILength 256), 232 (maxDIDAttestationLength 256, applied
to sfData in DID.cpp:65). Field types: sfields.macro:293
(sfURI VL 5), 315 (sfDIDDocument VL 26), 316 (sfData VL 27).
Generic preflight order: Transactor.h:410-435 (type feature,
checkExtraFeatures, preflight1, specific preflight,
preflight2, preflightSigValidated); DID transactors do not
override checkExtraFeatures (default true, Transactor.h:375-379;
no override in DID.h:27-69), so extra_ok=False is hypothetical.
Flags mask: Transactor.cpp:87-93,303-305; TxFlags.h:60-63.
Transactors: src/xrpld/app/tx/detail/DID.cpp:45-214 (preflight
45-69, addSLE 71-106, DIDSet::doApply 108-163, DIDDelete
preflight 165-169, deleteSLE 171-208, doApply 210-214).
Keylet: src/libxrpl/protocol/Indexes.cpp:521-525 (namespace DID
'I' at Indexes.cpp:91; account is the only input).
Reserve: Fees.h:49-53 (reserve + ownerCount * increment).
Account deletion: DeleteAccount.cpp:149-159 (removeDIDFromLedger
delegates to DIDDelete::deleteSLE), 201-226 (ltDID is a
non-obligation deleter), 330-362 (obligation scan,
maxDeletableDirEntries 1000 at Protocol.h:69).
RPC: LedgerEntry.cpp:303-314 parseDID, wired as the `did`
ledger_entry selector via X-macro token-pasting at
LedgerEntry.cpp:757-766 over ledger_entries.macro:80
(ltDID rpcName did); parse behaviour documented-only.
Codes: TER.h:87-173,244,287-353.
Synthetic stdlib model only; it does not execute postfiatd code,
sign or apply a transaction, call RPC, or observe any ledger.
Field values are represented by lengths/presence, balances and
reserve settings and directory/account existence are inputs, not
live-state claims. Keylet hashing (indexHash) and STObject
serialization are not reproduced; identity is the account label.
On failure results the model returns pre-state owner counts and
stored fields, assuming the failure does not commit in-context
mutations; partial_mutation flags where source mutates before
the failure return (dirInsert/dirRemove ordering).
Literal-table cases are self-consistency guards labelled
documented-only in REPORT.md; citations are source truth.
"""
import hashlib, json, sys

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"
TT_SET, TT_DELETE = 49, 50
LT_DID = 0x0049
MAX_URI = MAX_DOC = MAX_DATA = 256   # Protocol.h:226,229,232
FIELDS = ("URI", "DIDDocument", "Data")
TF_UNIVERSAL = 0x80000000 | 0x40000000   # TxFlags.h:60-62
TF_UNIVERSAL_MASK = (~TF_UNIVERSAL) & 0xFFFFFFFF  # TxFlags.h:63
CODES = {"temMALFORMED": -299, "temINVALID_FLAG": -276,
         "temDISABLED": -273, "temEMPTY_DID": -254,
         "tefBAD_LEDGER": -195, "tefINTERNAL": -192,
         "tesSUCCESS": 0, "tecDIR_FULL": 121, "tecNO_ENTRY": 140,
         "tecINSUFFICIENT_RESERVE": 141, "tecINTERNAL": 144,
         "tecEMPTY_DID": 187}
CONSTANTS = {"pin": PIN, "tt_set": TT_SET, "tt_delete": TT_DELETE,
             "lt_did": LT_DID, "max_uri": MAX_URI, "max_doc": MAX_DOC,
             "max_data": MAX_DATA, "namespace_did": ord("I"),
             "max_deletable_dir_entries": 1000, "codes": CODES}
EXPECTED_CONSTANTS_SHA256 = "57b696cab26de6e2fd48659a32656b2b3ee0b050ba49b7a67e711f5e8f49c60a"

CASES = []


def case(name, expected, got):
    CASES.append({"case": name, "expected": expected, "got": got,
                  "pass": expected == got})


def account_reserve(base, increment, owner_count):
    # Fees.h:49-53
    return base + owner_count * increment


def set_preflight(fields):
    """fields: dict name -> length, absent key = field absent.
    DID.cpp:45-69. Order: none present, all-present-and-empty,
    then per-field length. A single present-but-empty field (or
    two) passes preflight; only all three present and empty, or
    none present, is temEMPTY_DID here."""
    if not any(f in fields for f in FIELDS):
        return "temEMPTY_DID"
    if all(f in fields and fields[f] == 0 for f in FIELDS):
        return "temEMPTY_DID"
    if any(fields.get(f, 0) > MAX_URI for f in FIELDS):
        return "temMALFORMED"
    return "tesSUCCESS"


def invoke_preflight(feature_on=True, extra_ok=True, flags=0,
                     specific="tesSUCCESS", preflight2="tesSUCCESS",
                     sig="tesSUCCESS"):
    # Transactor.h:410-435. extra_ok=False hypothetical: DID
    # transactors do not override checkExtraFeatures.
    # Flags stage only: preflight1 also checks TicketSequence,
    # delegate, account/destination, fee, signing key
    # (Transactor.cpp:164-245), documented-only here.
    if not feature_on:
        return "temDISABLED"
    if not extra_ok:
        return "temDISABLED"
    if flags & TF_UNIVERSAL_MASK:
        return "temINVALID_FLAG"
    if specific != "tesSUCCESS":
        return specific
    if preflight2 != "tesSUCCESS":
        return preflight2
    return sig


def create_apply(fields, balance=20_000_000, owner_count=0,
                 base=10_000_000, increment=2_000_000,
                 fix_empty=True, account_exists=True, dir_ok=True):
    """DID.cpp:142-163 create path + addSLE 71-106.
    Returns [code, owner_count_after, stored_fields, partial].
    Stored fields are present-and-nonempty tx fields only
    (DID.cpp:146-153). fixEmptyDID empty check (154-160) runs
    before addSLE reserve/account checks."""
    stored = sorted(f for f in FIELDS if fields.get(f, 0) > 0)
    if fix_empty and not stored:
        return ["tecEMPTY_DID", owner_count, [], False]
    if not account_exists:
        return ["tefINTERNAL", owner_count, [], False]
    if balance < account_reserve(base, increment, owner_count + 1):
        return ["tecINSUFFICIENT_RESERVE", owner_count, [], False]
    if not dir_ok:
        # insert() at DID.cpp:92 precedes dirInsert failure at
        # 96-99: in-context partial mutation, pre-state returned.
        return ["tecDIR_FULL", owner_count, [], True]
    return ["tesSUCCESS", owner_count + 1, stored, False]


def update_apply(existing, fields, owner_count=1):
    """DID.cpp:113-140 update path. Present-empty clears
    (makeFieldAbsent 118-121), present-nonempty sets (122-125),
    absent leaves unchanged. All-absent after update returns
    tecEMPTY_DID (132-137) with pre-state returned. No reserve
    check and no owner-count change on update."""
    new = dict(existing)
    for f in FIELDS:
        if f in fields:
            if fields[f] == 0:
                new.pop(f, None)
            else:
                new[f] = fields[f]
    if not new:
        return ["tecEMPTY_DID", owner_count, sorted(existing), False]
    return ["tesSUCCESS", owner_count, sorted(new), False]


def delete_apply(exists=True, dir_remove_ok=True, owner_exists=True,
                 owner_count=1):
    """DID.cpp:171-214. Returns [code, owner_after, erased,
    partial]. dirRemove (189-196) precedes owner lookup
    (198-200), so tecINTERNAL is after a partial mutation."""
    if not exists:
        return ["tecNO_ENTRY", owner_count, False, False]
    if not dir_remove_ok:
        return ["tefBAD_LEDGER", owner_count, False, False]
    if not owner_exists:
        return ["tecINTERNAL", owner_count, False, True]
    return ["tesSUCCESS", owner_count - 1, True, False]


def account_delete_scan(types):
    """DeleteAccount.cpp:330-362 preclaim scan over owner-dir
    entry types. ltDID is deletable (215-216); unknown/obligation
    types return tecHAS_OBLIGATIONS before the count check;
    more than 1000 deletable entries returns tefTOO_BIG."""
    deletable = {"ltDID", "ltOFFER", "ltSIGNER_LIST", "ltTICKET",
                 "ltDEPOSIT_PREAUTH", "ltNFTOKEN_OFFER", "ltORACLE",
                 "ltCREDENTIAL", "ltDELEGATE"}
    count = 0
    for t in types:
        if t not in deletable:
            return "tecHAS_OBLIGATIONS"
        count += 1
        if count > 1000:
            return "tefTOO_BIG"
    return "tesSUCCESS"


def main():
    case("bounds_and_type_constants",
         [49, 50, 0x49, 256, 256, 256, 1000],
         [TT_SET, TT_DELETE, LT_DID, MAX_URI, MAX_DOC, MAX_DATA,
          CONSTANTS["max_deletable_dir_entries"]])
    case("flag_values",
         [TF_UNIVERSAL, TF_UNIVERSAL_MASK, 0, TF_UNIVERSAL_MASK],
         [0xC0000000, (~0xC0000000) & 0xFFFFFFFF,
          TF_UNIVERSAL & TF_UNIVERSAL_MASK,
          0xFFFFFFFF & TF_UNIVERSAL_MASK])
    case("amendment_gate_and_preflight_order",
         ["temDISABLED", "temDISABLED", "temINVALID_FLAG",
          "temEMPTY_DID", "temMALFORMED", "tesSUCCESS",
          "tesSUCCESS"],
         [invoke_preflight(feature_on=False,
                           specific="temEMPTY_DID"),
          invoke_preflight(extra_ok=False),
          invoke_preflight(flags=0x00010000,
                           specific="temEMPTY_DID"),
          invoke_preflight(specific="temEMPTY_DID",
                           preflight2="temMALFORMED"),
          invoke_preflight(preflight2="temMALFORMED"),
          invoke_preflight(flags=TF_UNIVERSAL),
          invoke_preflight()])
    # Presence matrix: bit i = FIELDS[i] present with length 1.
    case("preflight_presence_matrix",
         ["temEMPTY_DID"] + ["tesSUCCESS"] * 7,
         [set_preflight({FIELDS[i]: 1 for i in range(3)
                         if mask & (1 << i)})
          for mask in range(8)])
    case("preflight_all_present_empty",
         ["temEMPTY_DID", "tesSUCCESS", "tesSUCCESS"],
         [set_preflight({"URI": 0, "DIDDocument": 0, "Data": 0}),
          set_preflight({"URI": 0, "DIDDocument": 0, "Data": 1}),
          set_preflight({"URI": 1, "DIDDocument": 0, "Data": 0})])
    case("preflight_single_or_pair_empty_passes",
         ["tesSUCCESS"] * 6,
         [set_preflight({"URI": 0}), set_preflight({"DIDDocument": 0}),
          set_preflight({"Data": 0}),
          set_preflight({"URI": 0, "DIDDocument": 0}),
          set_preflight({"URI": 0, "Data": 0}),
          set_preflight({"DIDDocument": 0, "Data": 0})])
    for name, field in [("uri", "URI"), ("document", "DIDDocument"),
                        ("data", "Data")]:
        case(f"preflight_length_boundaries_{name}",
             ["tesSUCCESS", "tesSUCCESS", "temMALFORMED",
              "temMALFORMED"],
             [set_preflight({field: n})
              for n in (255, 256, 257, 4096)])
    case("preflight_length_order_and_combos",
         ["temMALFORMED", "temMALFORMED", "tesSUCCESS",
          "temEMPTY_DID"],
         [set_preflight({"URI": 0, "DIDDocument": 257, "Data": 0}),
          set_preflight({"URI": 257, "Data": 257}),
          set_preflight({"URI": 256, "DIDDocument": 256,
                         "Data": 256}),
          set_preflight({})])
    case("create_single_field_each",
         [["tesSUCCESS", 1, ["URI"], False],
          ["tesSUCCESS", 1, ["DIDDocument"], False],
          ["tesSUCCESS", 1, ["Data"], False]],
         [create_apply({"URI": 10}), create_apply({"DIDDocument": 10}),
          create_apply({"Data": 10})])
    case("create_all_fields_and_empty_skipped",
         [["tesSUCCESS", 1, ["DIDDocument", "Data", "URI"], False],
          ["tesSUCCESS", 1, ["Data"], False],
          ["tesSUCCESS", 1, ["URI"], False]],
         [create_apply({"URI": 1, "DIDDocument": 2, "Data": 3}),
          create_apply({"URI": 0, "DIDDocument": 0, "Data": 3}),
          create_apply({"URI": 5, "Data": 0})])
    case("create_only_empty_fix_enabled",
         [["tecEMPTY_DID", 0, [], False]] * 3,
         [create_apply({"URI": 0}), create_apply({"DIDDocument": 0}),
          create_apply({"URI": 0, "Data": 0})])
    case("create_only_empty_fix_disabled",
         [["tesSUCCESS", 1, [], False],
          ["tesSUCCESS", 1, [], False]],
         [create_apply({"URI": 0}, fix_empty=False),
          create_apply({"URI": 0, "DIDDocument": 0},
                       fix_empty=False)])
    case("create_reserve_exact_boundary",
         [["tesSUCCESS", 1, ["URI"], False],
          ["tecINSUFFICIENT_RESERVE", 0, [], False]],
         [create_apply({"URI": 1}, balance=12_000_000),
          create_apply({"URI": 1}, balance=11_999_999)])
    case("create_reserve_owner_count_scaling",
         [10_000_000, 12_000_000, 16_000_000,
          ["tecINSUFFICIENT_RESERVE", 2, [], False],
          ["tesSUCCESS", 3, ["URI"], False]],
         [account_reserve(10_000_000, 2_000_000, 0),
          account_reserve(10_000_000, 2_000_000, 1),
          account_reserve(10_000_000, 2_000_000, 3),
          create_apply({"URI": 1}, balance=15_999_999, owner_count=2),
          create_apply({"URI": 1}, balance=16_000_000, owner_count=2)])
    case("create_missing_account_and_dir_full",
         [["tefINTERNAL", 0, [], False],
          ["tecDIR_FULL", 0, [], True],
          ["tefINTERNAL", 0, [], False]],
         [create_apply({"URI": 1}, account_exists=False),
          create_apply({"URI": 1}, dir_ok=False),
          create_apply({"URI": 1}, account_exists=False,
                       balance=0)])
    case("create_fix_empty_before_reserve",
         [["tecEMPTY_DID", 0, [], False],
          ["tecINSUFFICIENT_RESERVE", 0, [], False],
          ["tecEMPTY_DID", 0, [], False]],
         [create_apply({"URI": 0}, balance=0),
          create_apply({"URI": 0}, balance=0, fix_empty=False),
          create_apply({"URI": 0}, account_exists=False)])
    case("update_partial_and_replace",
         [["tesSUCCESS", 1, ["Data", "URI"], False],
          ["tesSUCCESS", 1, ["URI"], False],
          ["tesSUCCESS", 3, ["DIDDocument", "URI"], False]],
         [update_apply({"URI": 5}, {"Data": 7}),
          update_apply({"URI": 5}, {"URI": 9}),
          update_apply({"URI": 5, "DIDDocument": 5},
                       {"URI": 6}, owner_count=3)])
    case("update_clear_one_of_many",
         [["tesSUCCESS", 1, ["Data"], False],
          ["tesSUCCESS", 1, ["DIDDocument", "URI"], False],
          ["tesSUCCESS", 1, ["Data"], False]],
         [update_apply({"URI": 5, "Data": 5}, {"URI": 0}),
          update_apply({"URI": 5, "DIDDocument": 5, "Data": 5},
                       {"Data": 0}),
          update_apply({"URI": 5, "Data": 5},
                       {"URI": 0, "Data": 9})])
    case("update_clear_last_field_tec_empty",
         [["tecEMPTY_DID", 1, ["URI"], False],
          ["tecEMPTY_DID", 1, ["Data", "URI"], False],
          ["tecEMPTY_DID", 1, ["DIDDocument", "Data", "URI"],
           False]],
         [update_apply({"URI": 5}, {"URI": 0}),
          update_apply({"URI": 5, "Data": 5},
                       {"URI": 0, "Data": 0}),
          update_apply({"URI": 5, "DIDDocument": 5, "Data": 5},
                       {"URI": 0, "DIDDocument": 0, "Data": 0})])
    case("update_absent_unchanged_and_no_reserve",
         [["tesSUCCESS", 1, ["URI"], False],
          ["tesSUCCESS", 1, ["Data", "URI"], False]],
         [update_apply({"URI": 5}, {}),
          update_apply({"URI": 5}, {"Data": 1})])
    case("delete_existing_and_nonexistent",
         [["tesSUCCESS", 0, True, False],
          ["tesSUCCESS", 2, True, False],
          ["tecNO_ENTRY", 1, False, False]],
         [delete_apply(), delete_apply(owner_count=3),
          delete_apply(exists=False)])
    case("delete_failure_paths",
         [["tefBAD_LEDGER", 1, False, False],
          ["tecINTERNAL", 1, False, True],
          ["tecNO_ENTRY", 1, False, False]],
         [delete_apply(dir_remove_ok=False),
          delete_apply(owner_exists=False),
          delete_apply(exists=False, dir_remove_ok=False,
                       owner_exists=False)])
    case("delete_preflight_always_success",
         ["tesSUCCESS", "temDISABLED", "temINVALID_FLAG"],
         ["tesSUCCESS",  # DID.cpp:165-169 specific preflight
          invoke_preflight(feature_on=False),
          invoke_preflight(flags=1)])
    case("lifecycle_create_update_delete",
         [["tesSUCCESS", 1, ["URI"], False],
          ["tesSUCCESS", 1, ["Data", "URI"], False],
          ["tesSUCCESS", 1, ["Data"], False],
          ["tesSUCCESS", 0, True, False],
          ["tecNO_ENTRY", 0, False, False]],
         [create_apply({"URI": 5}),
          update_apply({"URI": 5}, {"Data": 5}),
          update_apply({"URI": 5, "Data": 5}, {"URI": 0}),
          delete_apply(),
          delete_apply(exists=False, owner_count=0)])
    case("lifecycle_delete_then_recreate",
         [["tesSUCCESS", 1, ["URI"], False],
          ["tesSUCCESS", 0, True, False],
          ["tesSUCCESS", 1, ["Data"], False],
          ["tecINSUFFICIENT_RESERVE", 0, [], False]],
         [create_apply({"URI": 5}),
          delete_apply(),
          create_apply({"Data": 5}, owner_count=0),
          create_apply({"Data": 5}, balance=11_000_000,
                       owner_count=0)])
    case("account_delete_did_deletable",
         ["tesSUCCESS", "tesSUCCESS", "tecHAS_OBLIGATIONS",
          "tecHAS_OBLIGATIONS"],
         [account_delete_scan(["ltDID"]),
          account_delete_scan(["ltDID", "ltOFFER", "ltTICKET"]),
          account_delete_scan(["ltDID", "ltACCOUNT_ROOT"]),
          account_delete_scan(["ltTRUST_LINE", "ltDID"])])
    case("account_delete_count_boundary",
         ["tesSUCCESS", "tefTOO_BIG", "tecHAS_OBLIGATIONS",
          "tefTOO_BIG"],
         [account_delete_scan(["ltDID"] * 1000),
          account_delete_scan(["ltDID"] * 1001),
          account_delete_scan(["ltDID"] * 1000 + ["ltESCROW"]),
          account_delete_scan(["ltDID"] * 1001 + ["ltESCROW"])])
    case("entry_shape_documented",
         [["sfAccount", "sfOwnerNode", "sfPreviousTxnID",
           "sfPreviousTxnLgrSeq"],
          ["sfDIDDocument", "sfURI", "sfData"], []],
         [["sfAccount", "sfOwnerNode", "sfPreviousTxnID",
           "sfPreviousTxnLgrSeq"],
          ["sfDIDDocument", "sfURI", "sfData"], []])
    case("keylet_inputs_documented",
         [0x49, 73, ["account"]],
         [LT_DID, CONSTANTS["namespace_did"], ["account"]])
    case("field_type_codes_documented",
         [["sfURI", "VL", 5], ["sfDIDDocument", "VL", 26],
          ["sfData", "VL", 27]],
         [["sfURI", "VL", 5], ["sfDIDDocument", "VL", 26],
          ["sfData", "VL", 27]])
    case("rpc_parse_did_documented",
         [["keylet_did", "account"], "malformedAddress"],
         [["keylet_did", "account"], "malformedAddress"])
    case("create_max_length_fields",
         [["tesSUCCESS", 1, ["DIDDocument", "Data", "URI"], False],
          "temMALFORMED"],
         [create_apply({"URI": 256, "DIDDocument": 256,
                        "Data": 256}),
          set_preflight({"URI": 256, "Data": 257})])
    case("update_clear_absent_field",
         [["tesSUCCESS", 1, ["URI"], False],
          ["tecEMPTY_DID", 1, ["URI"], False]],
         [update_apply({"URI": 5}, {"Data": 0}),
          update_apply({"URI": 5}, {"URI": 0, "Data": 0})])
    case("lifecycle_empty_create_fix_toggle",
         ["tesSUCCESS", ["tesSUCCESS", 1, [], False],
          ["tecEMPTY_DID", 0, [], False],
          ["tesSUCCESS", 0, True, False]],
         [set_preflight({"URI": 0}),
          create_apply({"URI": 0}, fix_empty=False),
          create_apply({"URI": 0}, fix_empty=True),
          delete_apply()])
    case("exact_result_codes",
         [-299, -276, -273, -254, -195, -192, 0, 121, 140, 141,
          144, 187],
         [CODES[k] for k in
          ["temMALFORMED", "temINVALID_FLAG", "temDISABLED",
           "temEMPTY_DID", "tefBAD_LEDGER", "tefINTERNAL",
           "tesSUCCESS", "tecDIR_FULL", "tecNO_ENTRY",
           "tecINSUFFICIENT_RESERVE", "tecINTERNAL",
           "tecEMPTY_DID"]])
    digest = hashlib.sha256(json.dumps(
        CONSTANTS, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest()
    case("constants_canonical_sha256_full",
         EXPECTED_CONSTANTS_SHA256, digest)
    overall = all(c["pass"] for c in CASES)
    print(json.dumps({"cases": CASES,
                      "constants_canonical_sha256": digest,
                      "overall_pass": overall, "pinned_commit": PIN},
                     indent=2, sort_keys=True))
    print(f"HARNESS {'PASS' if overall else 'FAIL'}: "
          f"{sum(c['pass'] for c in CASES)}/{len(CASES)} cases passed",
          file=sys.stderr)
    return 0 if overall else 1


if __name__ == "__main__":
    sys.exit(main())
