#!/usr/bin/env bash
# Fetch postfiatd at the pinned commit, verify HEAD, and grep anchor
# symbols as spot checks. The greps below are anchors only: they do
# not verify every line cited in REPORT.md.
set -euo pipefail
PIN=0085a1ff885d6a446369cf73a4430f75af22be55
WORK="$(mktemp -d)"
echo "+ git init $WORK && cd $WORK"
git init -q "$WORK" && cd "$WORK"
echo "+ git remote add origin https://github.com/postfiatorg/postfiatd.git"
git remote add origin https://github.com/postfiatorg/postfiatd.git
echo "+ git fetch --depth 1 origin $PIN"
git fetch -q --depth 1 origin "$PIN"
echo "+ git checkout FETCH_HEAD"
git checkout -q FETCH_HEAD
echo "+ git rev-parse HEAD"
HEAD_SHA="$(git rev-parse HEAD)"
echo "$HEAD_SHA"
test "$HEAD_SHA" = "$PIN"
echo "PIN VERIFIED: HEAD == $PIN"
echo "+ grep -n maxDIDURILength include/xrpl/protocol/Protocol.h"
grep -n "maxDIDURILength" include/xrpl/protocol/Protocol.h
echo "+ grep -n maxDIDDocumentLength include/xrpl/protocol/Protocol.h"
grep -n "maxDIDDocumentLength" include/xrpl/protocol/Protocol.h
echo "+ grep -n maxDIDAttestationLength include/xrpl/protocol/Protocol.h"
grep -n "maxDIDAttestationLength" include/xrpl/protocol/Protocol.h
echo "+ grep -n ttDID_SET include/xrpl/protocol/detail/transactions.macro"
grep -n "ttDID_SET" include/xrpl/protocol/detail/transactions.macro
echo "+ grep -n ltDID include/xrpl/protocol/detail/ledger_entries.macro"
grep -n "ltDID" include/xrpl/protocol/detail/ledger_entries.macro
echo "+ grep -n DIDSet::preflight src/xrpld/app/tx/detail/DID.cpp"
grep -n "DIDSet::preflight" src/xrpld/app/tx/detail/DID.cpp
echo "+ grep -n DIDSet::doApply src/xrpld/app/tx/detail/DID.cpp"
grep -n "DIDSet::doApply" src/xrpld/app/tx/detail/DID.cpp
echo "+ grep -n DIDDelete::doApply src/xrpld/app/tx/detail/DID.cpp"
grep -n "DIDDelete::doApply" src/xrpld/app/tx/detail/DID.cpp
echo "+ grep -n fixEmptyDID src/xrpld/app/tx/detail/DID.cpp"
grep -n "fixEmptyDID" src/xrpld/app/tx/detail/DID.cpp
echo "+ grep -n removeDIDFromLedger src/xrpld/app/tx/detail/DeleteAccount.cpp"
grep -n "removeDIDFromLedger" src/xrpld/app/tx/detail/DeleteAccount.cpp
echo "+ grep -n tecEMPTY_DID include/xrpl/protocol/TER.h"
grep -n "tecEMPTY_DID" include/xrpl/protocol/TER.h
echo "UPSTREAM PIN CHECK PASS"
