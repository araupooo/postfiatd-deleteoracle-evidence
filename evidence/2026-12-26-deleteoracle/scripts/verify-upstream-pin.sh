#!/usr/bin/env bash
# Anchors-only check: this script verifies that the pinned upstream commit
# exists and that the source anchors cited in REPORT.md are present at that
# commit. It does not build or execute upstream code and does not verify
# behaviour beyond the presence of those anchors.
set -euo pipefail

PIN="0085a1ff885d6a446369cf73a4430f75af22be55"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

git init -q "$WORK/repo"
git -C "$WORK/repo" remote add origin https://github.com/postfiatorg/postfiatd.git
git -C "$WORK/repo" fetch -q --depth 1 origin "$PIN"
git -C "$WORK/repo" checkout -q FETCH_HEAD

HEAD="$(git -C "$WORK/repo" rev-parse HEAD)"
if [ "$HEAD" != "$PIN" ]; then
  echo "PIN MISMATCH: HEAD=$HEAD expected=$PIN" >&2
  exit 1
fi
echo "PIN VERIFIED: $PIN"

cd "$WORK/repo"
grep -n "DeleteOracle::preflight" src/xrpld/app/tx/detail/DeleteOracle.cpp
grep -n "DeleteOracle::preclaim" src/xrpld/app/tx/detail/DeleteOracle.cpp
grep -n "DeleteOracle::deleteOracle" src/xrpld/app/tx/detail/DeleteOracle.cpp
grep -n "DeleteOracle::doApply" src/xrpld/app/tx/detail/DeleteOracle.cpp
grep -n "terNO_ACCOUNT" src/xrpld/app/tx/detail/DeleteOracle.cpp
grep -n "tecNO_ENTRY" src/xrpld/app/tx/detail/DeleteOracle.cpp
grep -n "tecINTERNAL" src/xrpld/app/tx/detail/DeleteOracle.cpp
grep -n "tefBAD_LEDGER" src/xrpld/app/tx/detail/DeleteOracle.cpp
grep -n "dirRemove" src/xrpld/app/tx/detail/DeleteOracle.cpp
grep -n "adjustOwnerCount" src/xrpld/app/tx/detail/DeleteOracle.cpp
grep -n "sfPriceDataSeries).size() > 5" src/xrpld/app/tx/detail/DeleteOracle.cpp
grep -n "view.erase(sle)" src/xrpld/app/tx/detail/DeleteOracle.cpp
grep -n "ttORACLE_DELETE, 52" include/xrpl/protocol/detail/transactions.macro
grep -n "featurePriceOracle" include/xrpl/protocol/detail/transactions.macro
grep -n "sfOracleDocumentID, soeREQUIRED" include/xrpl/protocol/detail/transactions.macro
grep -n "ltORACLE, 0x0080" include/xrpl/protocol/detail/ledger_entries.macro
grep -n "sfOracleDocumentID,         UINT32,    51" include/xrpl/protocol/detail/sfields.macro
grep -n "maxOracleDataSeries = 10" include/xrpl/protocol/Protocol.h
grep -n "DeleteOracle::deleteOracle" src/xrpld/app/tx/detail/DeleteAccount.cpp
grep -n "using OracleDelete = DeleteOracle" src/xrpld/app/tx/detail/DeleteOracle.h

echo "UPSTREAM PIN CHECK PASS"
