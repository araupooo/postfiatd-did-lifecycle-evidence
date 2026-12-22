# Postfiatd DID lifecycle evidence

Pinned upstream: postfiatorg/postfiatd
`0085a1ff885d6a446369cf73a4430f75af22be55`. All citations are
file:line in that checkout. Path shorthand: DID.cpp/.h =
`src/xrpld/app/tx/detail/DID.cpp` / `.h`; Transactor.h/.cpp =
`src/xrpld/app/tx/detail/Transactor.h` / `.cpp`;
DeleteAccount.cpp = `src/xrpld/app/tx/detail/DeleteAccount.cpp`;
Indexes.cpp = `src/libxrpl/protocol/Indexes.cpp`;
LedgerEntry.cpp = `src/xrpld/rpc/handlers/LedgerEntry.cpp`;
Protocol.h, TER.h, TxFlags.h, Fees.h =
`include/xrpl/protocol/<name>`; transactions.macro,
ledger_entries.macro, features.macro, sfields.macro =
`include/xrpl/protocol/detail/<name>`.

Method: source trace plus an executable offline model
(`harness/model.py`, 38 cases, unedited output in `logs/`:
`logs/harness.json` is the full JSON output; `logs/harness.log`
is the single unedited PASS summary line the harness writes to
stderr, so it is thin by construction).
[FAKTA] = directly in cited source; [ESTIMASI] = modelled or
reported number, not measured on a live network; [ANALISIS] =
interpretation. Literal-table cases are self-consistency guards
labelled documented-only in INDEX.md; citations are source truth
for those values. Synthetic reserve settings in the harness
(base 10,000,000, increment 2,000,000 drops) are inputs, not
live fee claims [ESTIMASI]. Field values are modelled by
presence and length only.

Naming note: the three payload fields are sfURI, sfDIDDocument
and sfData (transactions.macro:647-651). There is no separate
attestation field: the attestation length constant is applied
to sfData (DID.cpp:65), and the DIDDocument length constant's
comment calls it a Data element (Protocol.h:225-226) [FAKTA].

## S1. Types, entry, generic gate

[FAKTA] Two transaction types: ttDID_SET 49 (sfDIDDocument,
sfURI, sfData all soeOPTIONAL) and ttDID_DELETE 50 (no payload
fields); both Delegation::delegatable, both gated on featureDID,
both noPriv (transactions.macro:643-658). The transactor classes
declare Normal consequences and only preflight/doApply (plus
deleteSLE helpers for delete); neither overrides
checkExtraFeatures or getFlagsMask (DID.h:27-69).
[FAKTA] featureDID and fixEmptyDID are both Supported::yes with
VoteBehavior::DefaultYes (features.macro:76,82); DefaultYes is
a voting default, not proof of activation on any network
[ANALISIS]. fixEmptyDID is a second, independent gate consulted
only inside DIDSet::doApply's create path (DID.cpp:154), not in
preflight [FAKTA].
[FAKTA] The ledger entry is ltDID 0x0049 with sfAccount,
sfOwnerNode, sfPreviousTxnID and sfPreviousTxnLgrSeq
soeREQUIRED and sfDIDDocument, sfURI, sfData soeOPTIONAL
(ledger_entries.macro:80-88). There is no soeDEFAULT field and
no DID-specific flag in the entry template [FAKTA].
[FAKTA] Bounds are all 256 bytes: maxDIDDocumentLength
(Protocol.h:226), maxDIDURILength (Protocol.h:229),
maxDIDAttestationLength (Protocol.h:232). Field types are
variable-length blobs: sfURI VL code 5 (sfields.macro:293),
sfDIDDocument VL code 26 (sfields.macro:315), sfData VL code 27
(sfields.macro:316).
[FAKTA] The keylet is ltDID plus indexHash over the DID
namespace ('I', Indexes.cpp:91) and the account only
(Indexes.cpp:521-525): at most one DID object per account, and
no field value participates in identity [ANALISIS from the
single input]. Keylet hashing itself is documented-only.
[FAKTA] Generic preflight order is type feature, then
checkExtraFeatures, then preflight1, then the specific
preflight, then preflight2, then preflightSigValidated
(Transactor.h:410-435); a disabled featureDID returns
temDISABLED before any DID-specific check. The default
checkExtraFeatures returns true (Transactor.h:375-379) and the
DID transactors do not override it, so the harness model's
extra_ok=False branch is hypothetical for DID [FAKTA]. The flag
mask is the base tfUniversalMask (Transactor.cpp:303-305;
tfUniversal = tfFullyCanonicalSig | tfInnerBatchTxn,
TxFlags.h:60-63), enforced as temINVALID_FLAG
(Transactor.cpp:87-93): any non-universal flag bit fails
preflight1 before DIDSet::preflight runs [ANALISIS from order].
preflight1 is not flags-only: it also checks TicketSequence
feature gating, delegate, account/destination validity, fee, and
signing key (Transactor.cpp:164-245). The harness model covers
only the flags stage of preflight1; its other checks are
documented-only [FAKTA].

## S2. DIDSet preflight: presence, emptiness, length

[FAKTA] DIDSet::preflight (DID.cpp:45-69) runs exactly three
checks in order. First, if none of sfURI/sfDIDDocument/sfData
is present, temEMPTY_DID (48-50). Second, if all three are
present and all three are empty, temEMPTY_DID (52-55). Third,
if any present field exceeds its 256 bound, temMALFORMED
(57-66; strictly greater, so 256 passes and 257 fails).
Otherwise tesSUCCESS (68).
[ANALISIS] The emptiness rule is narrower than "at least one
non-empty field": a single present-but-empty field, or any two
present-but-empty fields with the third absent, passes
preflight, because the second check requires all three present.
The harness presence matrix and empty-combination cases pin
this down; the consequence lands in doApply (S3/S4).
[FAKTA] Length is checked after emptiness, and there is no
content validation at all in preflight: no URI syntax, JSON, or
attestation format check exists in DID.cpp:45-69 [FAKTA by
absence in the cited function].

## S3. DIDSet create path and reserve

[FAKTA] doApply peeks keylet::did(account_) (DID.cpp:112-113);
absent means create. The new entry gets sfAccount = account_
(143-144), then each present-and-nonempty field is copied;
present-but-empty fields are skipped, so a stored entry never
carries a present-empty payload field from creation
(146-153) [ANALISIS from the set lambda].
[FAKTA] If fixEmptyDID is enabled and no payload field ended
up present, create returns tecEMPTY_DID before any reserve or
account check (154-160). This is the branch that catches the
single-empty-field transaction that passed preflight [ANALISIS
from S2 + branch order]. If fixEmptyDID is disabled, the same
transaction proceeds to addSLE and can create a DID entry with
no payload fields at all (154-162) [ANALISIS]; the harness
models both fix states. Which state any live network is in is
not claimed.
[FAKTA] addSLE (DID.cpp:71-106) order: peek the owner account,
missing returns tefINTERNAL (77-79); reserve check
balance < accountReserve(ownerCount + 1) returns
tecINSUFFICIENT_RESERVE (82-89), where accountReserve is
reserve base + ownerCount * increment (Fees.h:49-53), so
equality passes; insert the entry (92); dirInsert into the
owner directory, failure returns tecDIR_FULL (95-101) after the
insert, an in-context partial mutation the model flags;
sfOwnerNode is set from the page (100); owner count increments
by exactly 1 (102-103). Reserve is therefore charged once, on
create only, for one owner-count unit [ANALISIS].

## S4. DIDSet update path: partial fields and clearing

[FAKTA] If the entry exists, each payload field is handled
independently (DID.cpp:115-130): absent in the transaction
leaves the stored field unchanged; present-and-empty clears it
via makeFieldAbsent (118-121); present-and-nonempty overwrites
it (122-125). Partial updates touching one field are therefore
the normal case, and clearing is per-field [ANALISIS].
[FAKTA] After applying all three updates in-context, if no
payload field remains present the transaction returns
tecEMPTY_DID and view().update is not reached (132-139);
otherwise the entry updates and returns tesSUCCESS. Clearing
the last remaining field is thus rejected, while clearing one
of several succeeds. The model returns pre-state fields on
tecEMPTY_DID, assuming the failure result does not commit the
in-context clearing [ANALISIS].
[FAKTA] The update path has no reserve check, no owner-count
change, and no length re-check beyond preflight (113-140 by
absence): an account at or below reserve can still update or
clear fields, and owner count stays wherever creation put it
[ANALISIS].

## S5. DIDDelete

[FAKTA] DIDDelete::preflight unconditionally returns
tesSUCCESS (DID.cpp:165-169): there is no payload to validate,
so only the generic gate/flags order (S1) can fail it before
apply [ANALISIS].
[FAKTA] doApply deletes keylet::did(account_) for the
transaction account itself (210-214): an account can only
delete its own DID through this transaction, since the keylet
input is account_ [ANALISIS]. deleteSLE by keylet returns
tecNO_ENTRY if absent (171-179). The view overload removes the
entry from the owner directory first, failure returning
tefBAD_LEDGER (188-196); then peeks the owner account, missing
returning tecINTERNAL after the directory removal, a partial
mutation the model flags (198-200); then decrements owner
count by 1 (202-203), erases the entry, and returns tesSUCCESS
(205-207). Delete therefore releases exactly the one
owner-count unit creation charged [ANALISIS], and deleting a
nonexistent DID is tecNO_ENTRY, not a silent success.

## S6. Account deletion, RPC helper, invariants

[FAKTA] ltDID is a non-obligation entry for account deletion:
nonObligationDeleter maps it to removeDIDFromLedger
(DeleteAccount.cpp:215-216), which delegates to
DIDDelete::deleteSLE (149-159), so an account owning only a
DID (and other deletable entries) is not blocked by
tecHAS_OBLIGATIONS on that account. The preclaim scan returns
tecHAS_OBLIGATIONS on the first non-deletable type before the
count check, and tefTOO_BIG when deletable entries exceed
maxDeletableDirEntries = 1000 (DeleteAccount.cpp:330-362;
Protocol.h:69); exactly 1000 deletable entries pass the scan
[ANALISIS from the increment-then-compare order].
[FAKTA] The `did` ledger_entry RPC selector is wired up:
parseDID parses an AccountID parameter, returning a
malformedAddress error on failure and keylet::did(account).key
on success (LedgerEntry.cpp:303-314), and it is registered in
the ledgerEntryParsers table via X-macro token-pasting
(LedgerEntry.cpp:757-766: LEDGER_ENTRY expands to
{jss::rpcName, parse##name, tag} over ledger_entries.macro),
where ltDID's rpcName is `did` (ledger_entries.macro:80), so
the table contains {jss::did, parseDID, ltDID} [ANALISIS from
the macro expansion]. Pinned test code exercises the selector
(LedgerEntry_test.cpp:1761-1768). Parse behaviour beyond the
helper body is documented-only.
[FAKTA] A pinned-tree search for ltDID/sfDIDDocument found no
DID-specific invariant check: in non-test production code
outside the RPC helper, the only references are the
transactor, DeleteAccount, Indexes, and the macro/sfield
definitions (test references exist, e.g. DID_test.cpp,
jtx/did.h, LedgerEntry_test.cpp). Generic ledger invariants
are documented-only and not modelled.

## S7. Exact result codes

[FAKTA] Values counted from enum anchors in TER.h (implicit
entries increment): temMALFORMED -299 (TER.h:87),
temINVALID_FLAG -276 (111), temDISABLED -273 (114),
temEMPTY_DID -254 (138), tefBAD_LEDGER -195 (170),
tefINTERNAL -192 (173), tesSUCCESS 0 (244), tecDIR_FULL 121
(287), tecNO_ENTRY 140 (306), tecINSUFFICIENT_RESERVE 141
(307), tecINTERNAL 144 (310), tecEMPTY_DID 187 (353). The
tem/tec EMPTY_DID split is load-bearing: temEMPTY_DID is the
preflight malformed case, tecEMPTY_DID is the apply-time
empty-result case [ANALISIS].

## What this does not prove

- No live-network claim: amendment activation (featureDID,
  fixEmptyDID), reserve base/increment values, and balances are
  inputs or voting defaults, not observed state [ESTIMASI where
  modelled].
- The harness is an offline presence/length model. It does not
  execute postfiatd, serialize STObjects, hash keylets, verify
  signatures/delegation, or observe a ledger. Present-empty vs
  absent is modelled at the field-presence level the source
  branches on; wire encoding of an empty VL field is
  documented-only.
- Directory page mechanics beyond dirInsert/dirRemove success
  or failure, generic invariants, preflight1 checks other than
  the flags stage, and RPC parse behaviour beyond the parseDID
  helper body are documented-only (the `did` selector wiring
  itself is verified, S6).
- Failure-path state assumes tec/tef results do not commit
  in-context mutations; partial_mutation flags mark where
  source mutates before returning (create dirInsert, delete
  owner lookup).
