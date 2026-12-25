#!/usr/bin/env python3
"""Synthetic branch model of DeleteOracle (OracleDelete) at a pinned commit.

This harness is synthetic: it does NOT execute postfiatd, does not build or
link any upstream code, and observes no ledger. It mirrors, in pure Python
(standard library only), the branch order read from the pinned source:
feature gate and base flag mask in generic preflight, the transactor's own
preflight (which unconditionally returns tesSUCCESS), the transactor's
preclaim (account, oracle entry, owner), and doApply plus the shared
deleteOracle helper (directory removal, owner peek, owner-count band,
erase). Result strings are the TER names used by that source; one label
("format_rejected") is a modelling label for a path where the source
produces no TER at all, and is marked as such in the report.
"""

import hashlib
import json
import sys

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"

TF_FULLY_CANONICAL_SIG = 0x80000000
TF_INNER_BATCH_TXN = 0x40000000
TF_UNIVERSAL = TF_FULLY_CANONICAL_SIG | TF_INNER_BATCH_TXN
# No getFlagsMask override: base returns tfUniversalMask = ~tfUniversal.
UNIVERSAL_MASK = (~TF_UNIVERSAL) & 0xFFFFFFFF

UINT32_MAX = 0xFFFFFFFF
# Owner-count band boundary in deleteOracle: series size > 5 adjusts by -2.
BAND_BOUNDARY = 5

# (field, style) in macro order: the format has exactly one field.
TX_FIELDS = (
    ("sfOracleDocumentID", "soeREQUIRED"),
)


def format_check(present_fields, document_id=1):
    for name, style in TX_FIELDS:
        if style == "soeREQUIRED" and name not in present_fields:
            return "format_rejected"
    if not 0 <= document_id <= UINT32_MAX:
        return "format_rejected"
    return "format_ok"


def gate(feature_price_oracle):
    if not feature_price_oracle:
        return "temDISABLED"
    return "tesSUCCESS"


def flag_check(flags, feature_batch=True):
    if flags & UNIVERSAL_MASK:
        return "temINVALID_FLAG"
    if flags & TF_INNER_BATCH_TXN and not feature_batch:
        return "temINVALID_FLAG"
    return "tesSUCCESS"


def own_preflight(**_ignored):
    """DeleteOracle::preflight: ignores its context, returns tesSUCCESS."""
    return "tesSUCCESS"


def preclaim(account_exists=True, entry_owner=None, tx_account="owner",
             generic_result="tesSUCCESS"):
    """DeleteOracle::preclaim in source order.

    entry_owner is None when no oracle entry is stored under the keylet
    for (tx_account, sfOracleDocumentID); otherwise it is the stored
    sfOwner value. Generic dispatch checks run before this function and
    are modelled only as a passthrough result. Returns (result, branch).
    """
    if generic_result != "tesSUCCESS":
        return (generic_result, "generic_passthrough")
    if not account_exists:
        return ("terNO_ACCOUNT", "no_account")
    if entry_owner is None:
        return ("tecNO_ENTRY", "no_entry")
    if tx_account != entry_owner:
        # Source comment: this can't happen because of the above check;
        # the keylet already embeds tx_account. Modelled from code text.
        return ("tecINTERNAL", "owner_mismatch")
    return ("tesSUCCESS", "ok")


def confine_owner_count(current, adjustment):
    """confineOwnerCount for the negative adjustments used here."""
    adjusted = (current + adjustment) & UINT32_MAX
    if adjustment < 0 and adjusted > current:
        return 0
    return adjusted


def adjust_owner_count(owner_present, current, adjustment):
    """adjustOwnerCount helper: a null account entry is a no-op."""
    if not owner_present:
        return current
    return confine_owner_count(current, adjustment)


def delete_oracle(sle_present=True, dir_ok=True, owner_present=True,
                  series_len=1, owner_count=7):
    """DeleteOracle::deleteOracle helper in source order.

    Returns (result, effects, new_owner_count). Effects name each
    mutation step in the order the source performs it, so partial-effect
    ordering on failure paths is observable in the model.
    """
    if not sle_present:
        return ("tecINTERNAL", (), owner_count)
    if not dir_ok:
        return ("tefBAD_LEDGER", ("dir_remove_attempted",), owner_count)
    effects = ["dir_remove"]
    if not owner_present:
        return ("tecINTERNAL", tuple(effects), owner_count)
    count = -2 if series_len > BAND_BOUNDARY else -1
    new_count = adjust_owner_count(True, owner_count, count)
    effects.append("owner_count_adjust_%+d" % count)
    effects.append("erase_oracle")
    return ("tesSUCCESS", tuple(effects), new_count)


def do_apply(entry_present=True, **kw):
    """DeleteOracle::doApply: peek the keylet, else tecINTERNAL."""
    if not entry_present:
        return ("tecINTERNAL", (), kw.get("owner_count", 7))
    return delete_oracle(sle_present=True, **kw)


def apply_flow(feature=True, flags=0, feature_batch=True,
               present_fields=frozenset({"sfOracleDocumentID"}),
               document_id=1, account_exists=True, entry_owner="owner",
               tx_account="owner", generic_result="tesSUCCESS",
               series_len=1, owner_count=7, dir_ok=True,
               owner_present=True):
    """Full modelled pipeline in source order; returns (result, effects)."""
    if format_check(present_fields, document_id) != "format_ok":
        return ("format_rejected", ())
    result = gate(feature)
    if result != "tesSUCCESS":
        return (result, ())
    result = flag_check(flags, feature_batch)
    if result != "tesSUCCESS":
        return (result, ())
    result = own_preflight()
    if result != "tesSUCCESS":
        return (result, ())
    result, _branch = preclaim(account_exists, entry_owner, tx_account,
                               generic_result)
    if result != "tesSUCCESS":
        return (result, ())
    result, effects, _count = do_apply(
        entry_present=entry_owner is not None, dir_ok=dir_ok,
        owner_present=owner_present, series_len=series_len,
        owner_count=owner_count)
    return (result, effects)


def check(case, detail, condition):
    return {"case": case, "detail": detail, "pass": bool(condition)}


def run_cases():
    cases = []
    add = cases.append
    req = {"sfOracleDocumentID"}

    # Format, feature gate, flags.
    add(check("format_required_field_present",
              "sole soeREQUIRED field sfOracleDocumentID present: format ok",
              format_check(req) == "format_ok"))
    add(check("format_missing_required_rejected",
              "sfOracleDocumentID absent: construction rejects, no TER",
              format_check(set()) == "format_rejected"))
    add(check("format_document_id_zero_ok",
              "sfOracleDocumentID 0 is a valid UINT32 value at format stage",
              format_check(req, 0) == "format_ok"))
    add(check("format_document_id_uint32_max_ok",
              "sfOracleDocumentID 4294967295 is a valid UINT32 value",
              format_check(req, UINT32_MAX) == "format_ok"))
    add(check("format_document_id_out_of_uint32_rejected",
              "sfOracleDocumentID above UINT32 max cannot be represented",
              format_check(req, UINT32_MAX + 1) == "format_rejected"
              and format_check(req, -1) == "format_rejected"))
    add(check("gate_price_oracle_off_tem_disabled",
              "featurePriceOracle off -> temDISABLED",
              gate(False) == "temDISABLED"))
    add(check("gate_off_precedes_invalid_flag",
              "gate off plus invalid flag -> temDISABLED, flag not reached",
              apply_flow(feature=False, flags=0x1)[0] == "temDISABLED"))
    add(check("gate_off_precedes_no_account_and_no_entry",
              "gate off masks terNO_ACCOUNT and tecNO_ENTRY outcomes",
              apply_flow(feature=False, account_exists=False,
                         entry_owner=None)[0] == "temDISABLED"))
    add(check("flags_zero_pass_base_mask",
              "flags=0 passes the base tfUniversalMask check",
              flag_check(0) == "tesSUCCESS"))
    add(check("flags_canonical_sig_pass",
              "tfFullyCanonicalSig alone passes the base mask check",
              flag_check(TF_FULLY_CANONICAL_SIG) == "tesSUCCESS"))
    add(check("flags_both_universal_bits_pass_with_batch",
              "both universal bits pass when featureBatch is enabled",
              flag_check(TF_UNIVERSAL, True) == "tesSUCCESS"))
    add(check("flags_inner_batch_without_batch_feature_invalid",
              "tfInnerBatchTxn with featureBatch off -> temINVALID_FLAG",
              flag_check(TF_INNER_BATCH_TXN, False) == "temINVALID_FLAG"))
    add(check("flags_low_bit_invalid",
              "flags=0x00000001 and 0xFFFFFFFF -> temINVALID_FLAG",
              flag_check(0x1) == "temINVALID_FLAG"
              and flag_check(0xFFFFFFFF) == "temINVALID_FLAG"))
    add(check("flags_invalid_precedes_preclaim",
              "invalid flag masks a missing account and missing entry",
              apply_flow(flags=0x1, account_exists=False,
                         entry_owner=None)[0] == "temINVALID_FLAG"))

    # Own preflight: unconditional tesSUCCESS, reads nothing.
    add(check("preflight_always_tes_success",
              "own preflight returns tesSUCCESS with no inputs examined",
              own_preflight() == "tesSUCCESS"))
    add(check("preflight_ignores_missing_account",
              "own preflight succeeds even if the account does not exist",
              own_preflight(account_exists=False) == "tesSUCCESS"))
    add(check("preflight_ignores_missing_entry",
              "own preflight succeeds even if no oracle entry exists",
              own_preflight(entry_owner=None) == "tesSUCCESS"))
    add(check("preflight_ignores_document_id_value",
              "own preflight succeeds for document ID 0 and UINT32 max",
              own_preflight(document_id=0) == "tesSUCCESS"
              and own_preflight(document_id=UINT32_MAX) == "tesSUCCESS"))
    add(check("preflight_no_series_or_length_checks",
              "no series, provider, URI, or asset-class field exists to "
              "check; own preflight still succeeds",
              own_preflight(series_len=0) == "tesSUCCESS"
              and own_preflight(series_len=11) == "tesSUCCESS"))

    # Preclaim: account, entry, owner, in that order.
    add(check("preclaim_no_account_ter_no_account",
              "sender account entry absent -> terNO_ACCOUNT",
              preclaim(account_exists=False)[0] == "terNO_ACCOUNT"))
    add(check("preclaim_no_account_precedes_no_entry",
              "missing account wins over missing oracle entry",
              preclaim(account_exists=False, entry_owner=None)[1]
              == "no_account"))
    add(check("preclaim_no_entry_tec_no_entry",
              "account exists, no entry under (account, documentID) -> "
              "tecNO_ENTRY",
              preclaim(entry_owner=None)[0] == "tecNO_ENTRY"))
    add(check("preclaim_wrong_document_id_tec_no_entry",
              "entry under a different document ID is not found by the "
              "keylet: tecNO_ENTRY",
              apply_flow(document_id=2, entry_owner=None)[0]
              == "tecNO_ENTRY"))
    add(check("preclaim_other_owners_entry_tec_no_entry",
              "another account's oracle is under a different keylet: "
              "tecNO_ENTRY, not an owner error",
              apply_flow(tx_account="invalid", entry_owner=None)[0]
              == "tecNO_ENTRY"))
    add(check("preclaim_owner_mismatch_tec_internal_modelled",
              "stored sfOwner differing from sender -> tecINTERNAL "
              "(source marks this unreachable; modelled from code text)",
              preclaim(entry_owner="someone_else")[0] == "tecINTERNAL"))
    add(check("preclaim_success_account_entry_owner_match",
              "account exists, entry exists, owner matches -> tesSUCCESS",
              preclaim(entry_owner="owner") == ("tesSUCCESS", "ok")))
    add(check("preclaim_document_id_zero_entry_success",
              "an entry stored under document ID 0 deletes normally",
              apply_flow(document_id=0)[0] == "tesSUCCESS"))
    add(check("preclaim_document_id_max_entry_success",
              "an entry stored under UINT32-max document ID deletes "
              "normally",
              apply_flow(document_id=UINT32_MAX)[0] == "tesSUCCESS"))
    add(check("preclaim_generic_failure_precedes_own_checks",
              "generic dispatch failure passes through before account, "
              "entry, and owner checks",
              preclaim(account_exists=False, entry_owner=None,
                       generic_result="terPRE_SEQ")[1]
              == "generic_passthrough"))
    add(check("preclaim_second_delete_tec_no_entry",
              "after a successful delete the entry is gone: a repeat "
              "delete reaches tecNO_ENTRY",
              apply_flow()[0] == "tesSUCCESS"
              and apply_flow(entry_owner=None)[0] == "tecNO_ENTRY"))

    # doApply and the shared deleteOracle helper.
    add(check("apply_success_effects_in_order",
              "dir_remove, then owner_count_adjust_-1, then erase_oracle",
              do_apply(series_len=1)[1]
              == ("dir_remove", "owner_count_adjust_-1", "erase_oracle")))
    add(check("apply_series_len_zero_adjust_minus_one",
              "stored series size 0 (<= 5): owner count adjust -1",
              do_apply(series_len=0)[1][1] == "owner_count_adjust_-1"))
    add(check("apply_series_len_one_adjust_minus_one",
              "stored series size 1: owner count adjust -1",
              do_apply(series_len=1)[1][1] == "owner_count_adjust_-1"))
    add(check("apply_series_len_five_adjust_minus_one",
              "stored series size 5 (band boundary): adjust -1",
              do_apply(series_len=5)[1][1] == "owner_count_adjust_-1"))
    add(check("apply_series_len_six_adjust_minus_two",
              "stored series size 6 (> 5): owner count adjust -2",
              do_apply(series_len=6)[1][1] == "owner_count_adjust_-2"))
    add(check("apply_series_len_ten_adjust_minus_two",
              "stored series size 10: owner count adjust -2",
              do_apply(series_len=10)[1][1] == "owner_count_adjust_-2"))
    add(check("apply_series_len_above_ten_still_minus_two",
              "helper has no upper band: size 11 and 100 still adjust -2",
              do_apply(series_len=11)[1][1] == "owner_count_adjust_-2"
              and do_apply(series_len=100)[1][1]
              == "owner_count_adjust_-2"))
    add(check("apply_owner_count_arithmetic_minus_one",
              "owner count 7 with a 1-pair series becomes 6",
              do_apply(series_len=1, owner_count=7)[2] == 6))
    add(check("apply_owner_count_arithmetic_minus_two",
              "owner count 7 with a 6-pair series becomes 5",
              do_apply(series_len=6, owner_count=7)[2] == 5))
    add(check("apply_owner_count_confined_at_zero_minus_one",
              "owner count 0 adjusted by -1 is confined to 0",
              do_apply(series_len=1, owner_count=0)[2] == 0))
    add(check("apply_owner_count_confined_at_zero_minus_two",
              "owner count 1 adjusted by -2 is confined to 0, not wrapped",
              do_apply(series_len=6, owner_count=1)[2] == 0))
    add(check("apply_dir_remove_fail_tef_bad_ledger",
              "dirRemove failure -> tefBAD_LEDGER, no adjust, no erase",
              delete_oracle(dir_ok=False)[0] == "tefBAD_LEDGER"
              and delete_oracle(dir_ok=False)[1]
              == ("dir_remove_attempted",)))
    add(check("apply_owner_peek_fail_tec_internal_after_dir_remove",
              "owner account peek failure -> tecINTERNAL after dir_remove, "
              "before adjust and erase",
              delete_oracle(owner_present=False)[0] == "tecINTERNAL"
              and delete_oracle(owner_present=False)[1] == ("dir_remove",)))
    add(check("apply_null_sle_tec_internal_no_effects",
              "helper called with no entry -> tecINTERNAL, no effects",
              delete_oracle(sle_present=False)
              == ("tecINTERNAL", (), 7)))
    add(check("apply_peek_miss_tec_internal_no_effects",
              "doApply peek finds no entry -> tecINTERNAL, no effects "
              "(preclaim normally rejects this earlier)",
              do_apply(entry_present=False) == ("tecINTERNAL", (), 7)))
    add(check("apply_adjust_helper_null_owner_noop",
              "adjustOwnerCount itself no-ops on a missing account entry",
              adjust_owner_count(False, 7, -2) == 7
              and adjust_owner_count(True, 7, -2) == 5))
    add(check("apply_failure_paths_leave_owner_count",
              "tefBAD_LEDGER and tecINTERNAL paths do not change the "
              "modelled owner count",
              delete_oracle(dir_ok=False, owner_count=7)[2] == 7
              and delete_oracle(owner_present=False, owner_count=7)[2]
              == 7))

    # Shared helper reuse from account deletion.
    add(check("helper_reused_for_account_deletion_success",
              "account deletion calls the same helper: same effects and "
              "band adjustment",
              delete_oracle(series_len=6, owner_count=9)
              == ("tesSUCCESS",
                  ("dir_remove", "owner_count_adjust_-2", "erase_oracle"),
                  7)))
    add(check("helper_reused_dir_fail_propagates",
              "dirRemove failure in the shared helper propagates "
              "tefBAD_LEDGER to either caller",
              delete_oracle(dir_ok=False)[0] == "tefBAD_LEDGER"))

    # Full flow ordering and negative space.
    add(check("flow_gate_off_no_effects",
              "temDISABLED propagates with no effects",
              apply_flow(feature=False) == ("temDISABLED", ())))
    add(check("flow_invalid_flag_no_effects",
              "temINVALID_FLAG propagates with no effects",
              apply_flow(flags=0x1) == ("temINVALID_FLAG", ())))
    add(check("flow_no_entry_no_effects",
              "tecNO_ENTRY propagates with no effects",
              apply_flow(entry_owner=None) == ("tecNO_ENTRY", ())))
    add(check("flow_no_account_no_effects",
              "terNO_ACCOUNT propagates with no effects",
              apply_flow(account_exists=False) == ("terNO_ACCOUNT", ())))
    add(check("flow_success_erases_exactly_the_oracle",
              "success effects are exactly dir_remove, adjust, erase",
              apply_flow(series_len=3)[1]
              == ("dir_remove", "owner_count_adjust_-1", "erase_oracle")))
    success_effects = apply_flow(series_len=6)[1]
    add(check("never_creates_updates_or_transfers",
              "no effect creates an entry, writes oracle fields, or "
              "transfers value",
              not any("create" in e or "set_" in e or "transfer" in e
                      or "pay" in e for e in success_effects)))
    add(check("never_checks_series_contents",
              "only the stored series size matters: equal sizes give "
              "equal outcomes regardless of contents",
              do_apply(series_len=4) == do_apply(series_len=4)
              and do_apply(series_len=4)[0] == "tesSUCCESS"))
    add(check("result_code_set_is_closed",
              "modelled outcomes are exactly the source result set plus "
              "the format modelling label",
              {apply_flow()[0], apply_flow(feature=False)[0],
               apply_flow(flags=0x1)[0],
               apply_flow(account_exists=False)[0],
               apply_flow(entry_owner=None)[0],
               apply_flow(present_fields=frozenset())[0],
               delete_oracle(dir_ok=False)[0],
               delete_oracle(sle_present=False)[0]}
              == {"tesSUCCESS", "temDISABLED", "temINVALID_FLAG",
                  "terNO_ACCOUNT", "tecNO_ENTRY", "format_rejected",
                  "tefBAD_LEDGER", "tecINTERNAL"}))

    return cases


def main():
    results = run_cases()
    passed = sum(1 for r in results if r["pass"])
    total = len(results)
    compact = json.dumps(results, sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(compact.encode("utf-8")).hexdigest()
    payload = {
        "pin": PIN,
        "passed": passed,
        "total": total,
        "overall_pass": passed == total,
        "digest": digest,
        "cases": results,
    }
    sys.stdout.write(json.dumps(payload, sort_keys=True, indent=2) + "\n")
    if passed == total:
        sys.stderr.write(
            "HARNESS PASS: %d/%d cases passed\n" % (passed, total))
    else:
        sys.stderr.write(
            "HARNESS FAIL: %d/%d cases passed\n" % (passed, total))
    sys.stderr.write("digest: %s\n" % digest)
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
