# DeleteOracle — source evidence report

Pinned upstream: `postfiatorg/postfiatd` at commit `0085a1ff885d6a446369cf73a4430f75af22be55`. Every line citation
below was taken from a local checkout of that commit with `grep -n` / direct reading; no other source was used for
line numbers.

Labels: [FAKTA] is a fact read directly from the pinned source, with its citation (source-proven). [ANALISIS] is
modelled inference about how those facts compose. [ESTIMASI] is a numeric example computed from a stated rule, not a
measured value. The accompanying harness (`harness/model.py`) is synthetic: it does not execute postfiatd, builds and
links no upstream code, and observes no ledger. It mirrors branch order only. Section A8 separates what is
source-proven, what is only modelled, and what is unproven / not executed.

This transactor is small: one required field, a trivial own preflight, three preclaim branches, and a shared
deletion helper. The report therefore spends its length on ordering, masking, boundary values, failure-path partial
effects, and negative space rather than on volume of distinct branches, and it does not invent branches the source
does not contain.

## A1. Format, feature gates, and flags

- [FAKTA] The transaction type is `ttORACLE_DELETE`, numeric type 52, handled by class `OracleDelete`
  (`include/xrpl/protocol/detail/transactions.macro:681`), which is an alias for `DeleteOracle`
  (`src/xrpld/app/tx/detail/DeleteOracle.h:62`).
- [FAKTA] The macro entry marks the type `Delegation::delegatable`
  (`include/xrpl/protocol/detail/transactions.macro:682`), gates it on `featurePriceOracle`
  (`include/xrpl/protocol/detail/transactions.macro:683`), and assigns `noPriv`
  (`include/xrpl/protocol/detail/transactions.macro:684`).
- [FAKTA] The format lists exactly one field, `sfOracleDocumentID`, and it is required; there are no optional
  fields (`include/xrpl/protocol/detail/transactions.macro:685-687`).
- [FAKTA] `sfOracleDocumentID` is a UINT32 field with code 51
  (`include/xrpl/protocol/detail/sfields.macro:118`). Every UINT32 value, including 0 and 4294967295, is therefore
  representable in the format; the transactor applies no narrower range check anywhere
  (`src/xrpld/app/tx/detail/DeleteOracle.cpp:29-100`).
- [ANALISIS] Document ID 0 is not a sentinel in this transactor: it selects the entry stored under document ID 0,
  exactly as any other value selects its entry, because the value is used only as a keylet input
  (`src/xrpld/app/tx/detail/DeleteOracle.cpp:41-42`).
- [FAKTA] Transaction construction applies the type template and may throw (`src/libxrpl/protocol/STTx.cpp:88-93`); a
  missing `sfOracleDocumentID` is therefore rejected before any result code exists.
- [ANALISIS] The harness labels that outcome `format_rejected`; it is a modelling label, not a TER from the source.
- [FAKTA] `featurePriceOracle` is declared `Supported::yes` with `VoteBehavior::DefaultYes`
  (`include/xrpl/protocol/detail/features.macro:77`).
- [FAKTA] No fix amendment is read anywhere in this transactor: its three functions and the shared helper consult
  no amendment flag (`src/xrpld/app/tx/detail/DeleteOracle.cpp:29-100`), even though a related fix,
  `fixPriceOracleOrder` (`Supported::yes`, `VoteBehavior::DefaultNo`,
  `include/xrpl/protocol/detail/features.macro:42`), exists for the oracle feature family.
- [ANALISIS] Deletion behaviour is therefore identical on both sides of any oracle fix amendment; the only
  amendment-shaped gate that can change the outcome is `featurePriceOracle` itself, plus generic gates such as
  `featureBatch` for the inner-batch flag bit (below).
- [FAKTA] Generic preflight looks up the transaction's feature and returns `temDISABLED` when that feature is not
  enabled (`src/xrpld/app/tx/detail/Transactor.h:419-420`), before the extra-features check, `preflight1`, the
  transactor's own `preflight`, and `preflight2` (`src/xrpld/app/tx/detail/Transactor.h:422-434`). A disabled
  feature therefore masks an invalid flag, a missing account, and a missing oracle entry.
- [FAKTA] The transactor defines no `checkExtraFeatures` override, so the base implementation returning `true`
  applies (`src/xrpld/app/tx/detail/Transactor.h:375-379`); there is no second feature gate specific to this type.
  Its header declares only `preflight`, `preclaim`, `doApply`, and the static `deleteOracle` helper
  (`src/xrpld/app/tx/detail/DeleteOracle.h:45-59`).
- [FAKTA] The transactor also defines no `getFlagsMask` override (same header span,
  `src/xrpld/app/tx/detail/DeleteOracle.h:45-59`), so the base mask applies: `tfUniversalMask`
  (`src/xrpld/app/tx/detail/Transactor.cpp:302-306`), where `tfUniversal` is
  `tfFullyCanonicalSig | tfInnerBatchTxn` and `tfUniversalMask` is `~tfUniversal`
  (`include/xrpl/protocol/TxFlags.h:60-63`).
- [ANALISIS] No transaction-specific flag bit is therefore permitted: the only flag bits that can pass the mask are
  the two universal bits.
- [ESTIMASI] `tfUniversal` evaluates to `0xC0000000`, so the mask evaluates to `0x3FFFFFFF`; flags `0x00000001` and
  `0xFFFFFFFF` intersect the mask, while `0x00000000`, `0x80000000`, and `0xC0000000` do not.
- [FAKTA] Generic `preflight0` returns `temINVALID_FLAG` when `ctx.tx.getFlags() & flagMask` is nonzero
  (`src/xrpld/app/tx/detail/Transactor.cpp:87-93`), and it is invoked from `preflight1`
  (`src/xrpld/app/tx/detail/Transactor.cpp:183-184`). Separately, `preflight1` returns `temINVALID_FLAG` when
  `tfInnerBatchTxn` is set but `featureBatch` is not enabled (`src/xrpld/app/tx/detail/Transactor.cpp:234-235`).
- [ANALISIS] Flag ordering is observable in one direction only: the mask check runs before the inner-batch check,
  but both return `temINVALID_FLAG`, so a transaction violating both is indistinguishable from one violating either.
  Both run before the transactor's own preflight and before preclaim, so an invalid flag masks `terNO_ACCOUNT` and
  `tecNO_ENTRY`.
- [FAKTA] The class uses the `Normal` consequences factory (`src/xrpld/app/tx/detail/DeleteOracle.h:39`).
- [FAKTA] The ledger entry it deletes is `ltORACLE`, code `0x0080`
  (`include/xrpl/protocol/detail/ledger_entries.macro:439`), with required `sfOwner`, `sfProvider`,
  `sfPriceDataSeries`, `sfAssetClass`, `sfLastUpdateTime`, `sfOwnerNode`, `sfPreviousTxnID`, and
  `sfPreviousTxnLgrSeq`, and optional `sfOracleDocumentID` and `sfURI`
  (`include/xrpl/protocol/detail/ledger_entries.macro:440-449`).
- [FAKTA] Of those entry fields, this transactor reads only three: `sfOwner` in preclaim
  (`src/xrpld/app/tx/detail/DeleteOracle.cpp:48`), and `sfOwnerNode` and `sfPriceDataSeries` in the helper
  (`src/xrpld/app/tx/detail/DeleteOracle.cpp:70`, `src/xrpld/app/tx/detail/DeleteOracle.cpp:82-83`). Provider, URI,
  asset class, last update time, and previous-transaction fields are never examined before deletion.
- [FAKTA] Field types for the fields it does read: `sfOwner` is ACCOUNT code 2
  (`include/xrpl/protocol/detail/sfields.macro:325`), `sfOwnerNode` is UINT64 code 4
  (`include/xrpl/protocol/detail/sfields.macro:142`), and `sfPriceDataSeries` is ARRAY code 24
  (`include/xrpl/protocol/detail/sfields.macro:441`).
- [FAKTA] The entry key is `keylet::oracle(account, documentID)`, hashing account and document ID under the ORACLE
  namespace into an `ltORACLE` key (`src/libxrpl/protocol/Indexes.cpp:527-531`). Identity is therefore the pair
  (account, `sfOracleDocumentID`).
- [ANALISIS] Because the sender account is inside the key, an oracle belonging to another account is not "found but
  forbidden" by this transactor; it is simply not found, which is why the wrong-owner case surfaces as
  `tecNO_ENTRY` rather than as an ownership error (A3).
- [FAKTA] The one numeric constant in the transactor is the owner-count band boundary: a stored series size above
  5 adjusts the owner count by -2, otherwise by -1 (`src/xrpld/app/tx/detail/DeleteOracle.cpp:82-83`). The stored
  series itself is capped at creation time by `maxOracleDataSeries` 10
  (`include/xrpl/protocol/Protocol.h:298`), but the helper contains no upper band and no size validation.

## A2. Preflight (own)

- [FAKTA] `DeleteOracle::preflight` ignores its context entirely and unconditionally returns `tesSUCCESS`
  (`src/xrpld/app/tx/detail/DeleteOracle.cpp:29-33`). It reads no transaction field, no ledger state, and no
  feature flag.
- [ANALISIS] Every malformed-in-spirit input that survives format construction and generic preflight therefore
  reaches preclaim: a document ID naming no entry, a sender with no account, and any UINT32 document ID value all
  pass own preflight. There is no early `tem*` rejection specific to this type beyond the generic gate and flag
  checks in A1.
- [ANALISIS] This also means own preflight can never mask a preclaim outcome, and no ordering question exists
  inside it: it has exactly one branch.
- [FAKTA] The declaration returns `NotTEC` (`src/xrpld/app/tx/detail/DeleteOracle.h:45-46`), consistent with a
  preflight-stage result, even though the only value returned is `tesSUCCESS`
  (`src/xrpld/app/tx/detail/DeleteOracle.cpp:32`).

## A3. Preclaim: account, entry, owner

- [FAKTA] Before the transactor's preclaim runs, generic dispatch performs sequence, prior-transaction/last-ledger,
  signature, fee, and permission checks, returning early on any failure, and only then calls the transactor's
  preclaim (`src/xrpld/app/tx/detail/applySteps.cpp:196-221`).
- [ANALISIS] A generic failure therefore precedes and masks every oracle-specific outcome below; the harness models
  the flow ordering but does not reimplement those generic checks.
- [FAKTA] Step 1: if the sender account entry does not exist, the result is `terNO_ACCOUNT`, a line the source
  marks `LCOV_EXCL_LINE` (`src/xrpld/app/tx/detail/DeleteOracle.cpp:38-39`). This precedes the entry lookup, so a
  missing account masks a missing oracle entry.
- [FAKTA] Step 2: the oracle entry is read by `keylet::oracle(sfAccount, sfOracleDocumentID)`; if absent, the
  result is `tecNO_ENTRY` (`src/xrpld/app/tx/detail/DeleteOracle.cpp:41-47`).
- [ANALISIS] Three distinct situations collapse into that one code: the document ID was never used by this account,
  the entry was already deleted, and the entry exists but under a different account (different keylet). A caller
  seeing only `tecNO_ENTRY` cannot tell which occurred. In particular, deletion is not idempotent: a second
  identical delete returns `tecNO_ENTRY`, not success.
- [FAKTA] Step 3: if the sender differs from the stored `sfOwner`, the result is `tecINTERNAL`, inside an
  `LCOV_EXCL_START`/`LCOV_EXCL_STOP` block whose comment states this cannot happen because of the preceding check
  (`src/xrpld/app/tx/detail/DeleteOracle.cpp:48-55`).
- [ANALISIS] That reading is correct for entries created through the normal path, since the keylet embeds the
  sender account and creation stores that same account as `sfOwner`; the branch is defensive. The harness models
  it from the code text and labels it as modelled, not as a reachable outcome.
- [FAKTA] Otherwise preclaim returns `tesSUCCESS` (`src/xrpld/app/tx/detail/DeleteOracle.cpp:56`). Preclaim reads
  no reserve, balance, fee, series content, provider, URI, asset class, or update-time field; an oracle in any
  stored state is deletable by its owner account as far as this transactor is concerned.
- [ANALISIS] There is also no check that the stored `sfOracleDocumentID` field (optional on the entry,
  `include/xrpl/protocol/detail/ledger_entries.macro:441`) matches the transaction value: identity comes from the
  keylet alone, so an entry whose optional field is absent or stale is still deleted by key.

## A4. Apply: doApply entry point

- [FAKTA] `doApply` peeks the oracle keylet for (account, `sfOracleDocumentID`); if present, it delegates to the
  static `deleteOracle` helper with the view, the entry, the account, and the journal, and returns the helper's
  result unchanged (`src/xrpld/app/tx/detail/DeleteOracle.cpp:93-98`).
- [FAKTA] If the peek finds nothing, `doApply` returns `tecINTERNAL`, marked `LCOV_EXCL_LINE`
  (`src/xrpld/app/tx/detail/DeleteOracle.cpp:99`).
- [ANALISIS] That miss path is unreachable in the normal pipeline, because preclaim already returned `tecNO_ENTRY`
  for the same keylet; it can only fire if state changed between preclaim and apply within the surrounding
  machinery, which this pack does not model. Note the code asymmetry: the same "no entry" fact is `tecNO_ENTRY`
  in preclaim and `tecINTERNAL` in apply.
- [FAKTA] `doApply` itself performs no mutation; every effect lives in the helper
  (`src/xrpld/app/tx/detail/DeleteOracle.cpp:93-100`).

## A5. Apply: the shared deleteOracle helper

- [FAKTA] The helper is a public static function taking a view, an entry pointer, an account, and a journal
  (`src/xrpld/app/tx/detail/DeleteOracle.h:54-59`), defined at
  `src/xrpld/app/tx/detail/DeleteOracle.cpp:59-90`.
- [FAKTA] Step 1: a null entry pointer returns `tecINTERNAL`, marked `LCOV_EXCL_LINE`
  (`src/xrpld/app/tx/detail/DeleteOracle.cpp:66-67`), before any mutation.
- [FAKTA] Step 2: the entry is removed from the owner's directory via
  `view.dirRemove(keylet::ownerDir(account), sfOwnerNode, entry key, true)`; failure returns `tefBAD_LEDGER`
  inside an `LCOV_EXCL_START`/`LCOV_EXCL_STOP` block (`src/xrpld/app/tx/detail/DeleteOracle.cpp:69-76`).
- [ANALISIS] On the `tefBAD_LEDGER` path, no owner-count adjustment and no erase have happened yet; directory
  removal is attempted first precisely so that this failure leaves the entry and the count untouched in the
  helper's own sequencing. Whether any partial directory effect persists is a property of the surrounding apply
  machinery (A8).
- [FAKTA] Step 3: the owner account entry is peeked; if absent, the result is `tecINTERNAL`, marked
  `LCOV_EXCL_LINE` (`src/xrpld/app/tx/detail/DeleteOracle.cpp:78-80`).
- [ANALISIS] This is the one failure path with a preceding successful mutation inside the helper: the directory
  removal of step 2 has already happened when this `tecINTERNAL` returns, while the owner-count adjustment and
  the erase have not. The harness records effects in order so this partial-effect shape is explicit.
- [FAKTA] Step 4: the adjustment is -2 when the stored `sfPriceDataSeries` size is above 5, else -1
  (`src/xrpld/app/tx/detail/DeleteOracle.cpp:82-83`), applied through `adjustOwnerCount`
  (`src/xrpld/app/tx/detail/DeleteOracle.cpp:85`).
- [ESTIMASI] Band examples: stored sizes 0, 1, and 5 adjust by -1; sizes 6 and 10 adjust by -2. The helper has no
  upper band, so a hypothetical stored size of 11 or 100 would also adjust by -2; sizes above 10 cannot arise
  through the capped creation path (`include/xrpl/protocol/Protocol.h:298`) and are modelled only as helper
  arithmetic.
- [FAKTA] `adjustOwnerCount` writes the confined count back to the account entry and updates it in the view; a
  null account entry is a no-op inside that helper (`src/libxrpl/ledger/View.cpp:1111-1126`), although
  `deleteOracle` has already returned `tecINTERNAL` for a missing owner before reaching it, so the no-op guard is
  not what protects this call site.
- [FAKTA] The confinement keeps the count from wrapping: a negative adjustment that would underflow the unsigned
  count is clamped to 0 (`src/libxrpl/ledger/View.cpp:679-694`).
- [ESTIMASI] Owner-count examples: 7 with a 1-pair series becomes 6; 7 with a 6-pair series becomes 5; 0 adjusted
  by -1 stays 0; 1 adjusted by -2 becomes 0 rather than wrapping.
- [FAKTA] Step 5: the entry is erased from the view and the helper returns `tesSUCCESS`
  (`src/xrpld/app/tx/detail/DeleteOracle.cpp:87-89`). Erase is last: every failure return precedes it.
- [ANALISIS] Negative space: the helper never creates or updates an oracle entry, never writes any oracle field,
  never transfers value, never refunds or charges anything itself, and never touches any other account's directory
  or entries. Its complete effect set on success is directory removal, one owner-count adjustment, and one erase.

## A6. Shared-helper reuse: account deletion

- [FAKTA] The same helper is called when an account is deleted: `removeOracleFromLedger` forwards the view, the
  entry, and the account to `DeleteOracle::deleteOracle` and returns its result
  (`src/xrpld/app/tx/detail/DeleteAccount.cpp:160-171`).
- [ANALISIS] Oracle cleanup during account deletion therefore inherits exactly the band adjustment, the
  directory-first ordering, and the `tefBAD_LEDGER` / `tecINTERNAL` failure shapes of A5, without passing through
  this transactor's format, gate, preflight, or preclaim. The harness models the helper once and exercises it
  under both callers rather than duplicating it.
- [FAKTA] The upstream test suite covers that composition: deleting the account deletes its oracles
  (`src/test/app/Oracle_test.cpp:557-570`).

## A7. Result codes and negative cases

- [FAKTA] `tesSUCCESS` is code 0 (`include/xrpl/protocol/TER.h:244`); `temINVALID_FLAG` and `temDISABLED` are
  adjacent tem codes (`include/xrpl/protocol/TER.h:111-114`); `tefBAD_LEDGER` sits in the tef range
  (`include/xrpl/protocol/TER.h:170`); `terNO_ACCOUNT` sits in the ter range
  (`include/xrpl/protocol/TER.h:217`); `tecNO_ENTRY` is 140 and `tecINTERNAL` is 144
  (`include/xrpl/protocol/TER.h:306`, `include/xrpl/protocol/TER.h:310`).
- [ANALISIS] Complete negative-case map, in the order the checks can first fire: missing `sfOracleDocumentID`
  (construction rejection, no TER); feature off (`temDISABLED`); any non-universal flag bit, or the inner-batch
  bit without `featureBatch` (`temINVALID_FLAG`); generic preclaim failure (passthrough); missing sender account
  (`terNO_ACCOUNT`); no entry under (account, document ID) (`tecNO_ENTRY`); stored owner mismatch
  (`tecINTERNAL`, defensive and source-marked unreachable); apply-time peek miss (`tecINTERNAL`); null entry to
  the helper (`tecINTERNAL`); directory removal failure (`tefBAD_LEDGER`); owner account peek failure after
  directory removal (`tecINTERNAL`).
- [ANALISIS] `tecINTERNAL` is overloaded across four distinct sites in this one small transactor (preclaim owner
  mismatch, doApply peek miss, helper null entry, helper owner peek failure), three of them marked
  `LCOV_EXCL_LINE` or inside exclusion blocks. A caller seeing only the code cannot tell which site fired, and
  only the owner-peek site follows a successful mutation.
- [ANALISIS] Equally, `tecNO_ENTRY` collapses never-created, already-deleted, wrong-document-ID, and
  other-account's-entry into one outcome, because identity is the keylet pair and nothing else is consulted.
- [FAKTA] The upstream test suite exercises the headline negative cases: an unfunded sender gives `terNO_ACCOUNT`,
  a wrong document ID gives `tecNO_ENTRY`, a different funded owner gives `tecNO_ENTRY`, and invalid flags give
  `temINVALID_FLAG` (`src/test/app/Oracle_test.cpp:481-510`).
- [FAKTA] The same suite exercises both owner-count bands on delete: a 1-pair series adjusts by 1 and a 6-pair
  series adjusts by 2, with the entry gone afterwards (`src/test/app/Oracle_test.cpp:514-556`).

## A8. Limitations: proven, modelled, unproven

- Source-proven [FAKTA]: format, gate, flag mask, trivial own preflight, preclaim branch order, helper step order,
  band boundary, result codes, and shared-helper reuse as cited above, at the single pinned commit named at the
  top. Behaviour at any other commit is out of scope.
- Modelled only [ANALISIS]/[ESTIMASI]: the harness mirrors that branch order in Python with synthetic inputs. It
  does not execute postfiatd, does not serialize transactions, and observes no ledger, so it cannot evidence
  consensus, fee, signature, sequence, delegation, or directory behaviour beyond the sequencing stated in the
  source. Boundary expansions (document ID 0 and UINT32 max, stored sizes 0/5/6/10 and above 10, owner-count
  confinement at zero, repeat deletion) are modelled consequences of the cited rules, checked for internal
  consistency by the harness cases, not measured on a ledger.
- Unproven / not executed: paths the source marks `LCOV_EXCL_LINE` or wraps in exclusion blocks
  (`terNO_ACCOUNT` in preclaim, the owner-mismatch `tecINTERNAL`, the doApply peek-miss `tecINTERNAL`, the helper
  null-entry and owner-peek `tecINTERNAL` returns, and the `tefBAD_LEDGER` directory failure) are modelled from
  the code text; no claim is made that upstream tests reach them, and the owner-mismatch branch is source-stated
  to be unreachable. Partial-effect persistence after a failing helper step, directory-page behaviour, and
  invariant enforcement are not analysed. The missing-required-field path produces no TER in the source; its
  harness label is a modelling label, flagged wherever it appears.
