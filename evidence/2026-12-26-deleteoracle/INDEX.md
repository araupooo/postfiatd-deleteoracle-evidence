# Claim index — DeleteOracle

Pinned upstream commit `0085a1ff885d6a446369cf73a4430f75af22be55`. One row per harness case in `harness/model.py`, in harness order. The harness is synthetic and does not execute postfiatd.

| Claim | Citation; harness case | Expected | Status |
|---|---|---|---|
| C1 | `include/xrpl/protocol/detail/transactions.macro:685-687`; `format_required_field_present` | format ok | verified |
| C2 | `include/xrpl/protocol/detail/transactions.macro:685-687; src/libxrpl/protocol/STTx.cpp:88-93`; `format_missing_required_rejected` | format_rejected (modelling label, no TER) | verified |
| C3 | `include/xrpl/protocol/detail/sfields.macro:118`; `format_document_id_zero_ok` | format ok (UINT32 lower bound) | verified |
| C4 | `include/xrpl/protocol/detail/sfields.macro:118`; `format_document_id_uint32_max_ok` | format ok (UINT32 upper bound) | verified |
| C5 | `include/xrpl/protocol/detail/sfields.macro:118`; `format_document_id_out_of_uint32_rejected` | format_rejected (modelling label) | verified |
| C6 | `include/xrpl/protocol/detail/transactions.macro:683; src/xrpld/app/tx/detail/Transactor.h:419-420`; `gate_price_oracle_off_tem_disabled` | temDISABLED | verified |
| C7 | `src/xrpld/app/tx/detail/Transactor.h:419-428`; `gate_off_precedes_invalid_flag` | temDISABLED, flag not reached | verified |
| C8 | `src/xrpld/app/tx/detail/Transactor.h:419-428; src/xrpld/app/tx/detail/DeleteOracle.cpp:38-47`; `gate_off_precedes_no_account_and_no_entry` | temDISABLED, preclaim not reached | verified |
| C9 | `src/xrpld/app/tx/detail/DeleteOracle.h:45-59; src/xrpld/app/tx/detail/Transactor.cpp:302-306`; `flags_zero_pass_base_mask` | tesSUCCESS | verified |
| C10 | `include/xrpl/protocol/TxFlags.h:60-63`; `flags_canonical_sig_pass` | tesSUCCESS | verified |
| C11 | `include/xrpl/protocol/TxFlags.h:60-63; src/xrpld/app/tx/detail/Transactor.cpp:234-235`; `flags_both_universal_bits_pass_with_batch` | tesSUCCESS | verified |
| C12 | `src/xrpld/app/tx/detail/Transactor.cpp:234-235`; `flags_inner_batch_without_batch_feature_invalid` | temINVALID_FLAG | verified |
| C13 | `include/xrpl/protocol/TxFlags.h:60-63; src/xrpld/app/tx/detail/Transactor.cpp:87-93`; `flags_low_bit_invalid` | temINVALID_FLAG | verified |
| C14 | `src/xrpld/app/tx/detail/Transactor.h:422-434; src/xrpld/app/tx/detail/DeleteOracle.cpp:38-47`; `flags_invalid_precedes_preclaim` | temINVALID_FLAG, preclaim not reached | verified |
| C15 | `src/xrpld/app/tx/detail/DeleteOracle.cpp:29-33`; `preflight_always_tes_success` | tesSUCCESS | verified |
| C16 | `src/xrpld/app/tx/detail/DeleteOracle.cpp:29-33`; `preflight_ignores_missing_account` | tesSUCCESS (account not read) | verified |
| C17 | `src/xrpld/app/tx/detail/DeleteOracle.cpp:29-33`; `preflight_ignores_missing_entry` | tesSUCCESS (entry not read) | verified |
| C18 | `src/xrpld/app/tx/detail/DeleteOracle.cpp:29-33`; `preflight_ignores_document_id_value` | tesSUCCESS (document ID not read) | verified |
| C19 | `src/xrpld/app/tx/detail/DeleteOracle.cpp:29-33; include/xrpl/protocol/detail/transactions.macro:685-687`; `preflight_no_series_or_length_checks` | tesSUCCESS (no such fields) | verified |
| C20 | `src/xrpld/app/tx/detail/DeleteOracle.cpp:38-39`; `preclaim_no_account_ter_no_account` | terNO_ACCOUNT | verified |
| C21 | `src/xrpld/app/tx/detail/DeleteOracle.cpp:38-47`; `preclaim_no_account_precedes_no_entry` | terNO_ACCOUNT (no_account branch) | verified |
| C22 | `src/xrpld/app/tx/detail/DeleteOracle.cpp:41-47`; `preclaim_no_entry_tec_no_entry` | tecNO_ENTRY | verified |
| C23 | `src/xrpld/app/tx/detail/DeleteOracle.cpp:41-47; src/libxrpl/protocol/Indexes.cpp:527-531`; `preclaim_wrong_document_id_tec_no_entry` | tecNO_ENTRY | verified |
| C24 | `src/xrpld/app/tx/detail/DeleteOracle.cpp:41-47; src/libxrpl/protocol/Indexes.cpp:527-531`; `preclaim_other_owners_entry_tec_no_entry` | tecNO_ENTRY (not an owner error) | verified |
| C25 | `src/xrpld/app/tx/detail/DeleteOracle.cpp:48-55`; `preclaim_owner_mismatch_tec_internal_modelled` | tecINTERNAL (modelled, source-unreachable) | verified |
| C26 | `src/xrpld/app/tx/detail/DeleteOracle.cpp:38-56`; `preclaim_success_account_entry_owner_match` | tesSUCCESS | verified |
| C27 | `src/xrpld/app/tx/detail/DeleteOracle.cpp:41-56`; `preclaim_document_id_zero_entry_success` | tesSUCCESS | verified |
| C28 | `src/xrpld/app/tx/detail/DeleteOracle.cpp:41-56`; `preclaim_document_id_max_entry_success` | tesSUCCESS | verified |
| C29 | `src/xrpld/app/tx/detail/applySteps.cpp:196-221`; `preclaim_generic_failure_precedes_own_checks` | generic result passthrough | verified |
| C30 | `src/xrpld/app/tx/detail/DeleteOracle.cpp:41-47,87-89`; `preclaim_second_delete_tec_no_entry` | tesSUCCESS then tecNO_ENTRY | verified |
| C31 | `src/xrpld/app/tx/detail/DeleteOracle.cpp:69-89`; `apply_success_effects_in_order` | tesSUCCESS, erase last | verified |
| C32 | `src/xrpld/app/tx/detail/DeleteOracle.cpp:82-83`; `apply_series_len_zero_adjust_minus_one` | owner count adjust -1 | verified |
| C33 | `src/xrpld/app/tx/detail/DeleteOracle.cpp:82-83`; `apply_series_len_one_adjust_minus_one` | owner count adjust -1 | verified |
| C34 | `src/xrpld/app/tx/detail/DeleteOracle.cpp:82-83`; `apply_series_len_five_adjust_minus_one` | owner count adjust -1 (band boundary) | verified |
| C35 | `src/xrpld/app/tx/detail/DeleteOracle.cpp:82-83`; `apply_series_len_six_adjust_minus_two` | owner count adjust -2 | verified |
| C36 | `src/xrpld/app/tx/detail/DeleteOracle.cpp:82-83; include/xrpl/protocol/Protocol.h:298`; `apply_series_len_ten_adjust_minus_two` | owner count adjust -2 | verified |
| C37 | `src/xrpld/app/tx/detail/DeleteOracle.cpp:82-83`; `apply_series_len_above_ten_still_minus_two` | owner count adjust -2 (no upper band) | verified |
| C38 | `src/xrpld/app/tx/detail/DeleteOracle.cpp:82-85`; `apply_owner_count_arithmetic_minus_one` | owner count 7 -> 6 | verified |
| C39 | `src/xrpld/app/tx/detail/DeleteOracle.cpp:82-85`; `apply_owner_count_arithmetic_minus_two` | owner count 7 -> 5 | verified |
| C40 | `src/libxrpl/ledger/View.cpp:679-694`; `apply_owner_count_confined_at_zero_minus_one` | owner count confined to 0 | verified |
| C41 | `src/libxrpl/ledger/View.cpp:679-694`; `apply_owner_count_confined_at_zero_minus_two` | owner count confined to 0 | verified |
| C42 | `src/xrpld/app/tx/detail/DeleteOracle.cpp:69-76`; `apply_dir_remove_fail_tef_bad_ledger` | tefBAD_LEDGER, no adjust or erase | verified |
| C43 | `src/xrpld/app/tx/detail/DeleteOracle.cpp:69-80`; `apply_owner_peek_fail_tec_internal_after_dir_remove` | tecINTERNAL after dir_remove | verified |
| C44 | `src/xrpld/app/tx/detail/DeleteOracle.cpp:66-67`; `apply_null_sle_tec_internal_no_effects` | tecINTERNAL, no effects | verified |
| C45 | `src/xrpld/app/tx/detail/DeleteOracle.cpp:93-100`; `apply_peek_miss_tec_internal_no_effects` | tecINTERNAL, no effects | verified |
| C46 | `src/libxrpl/ledger/View.cpp:1111-1126`; `apply_adjust_helper_null_owner_noop` | null owner no-op; present owner adjusted | verified |
| C47 | `src/xrpld/app/tx/detail/DeleteOracle.cpp:69-85`; `apply_failure_paths_leave_owner_count` | owner count unchanged on failure | verified |
| C48 | `src/xrpld/app/tx/detail/DeleteAccount.cpp:160-171; src/xrpld/app/tx/detail/DeleteOracle.cpp:59-90`; `helper_reused_for_account_deletion_success` | tesSUCCESS, same helper effects | verified |
| C49 | `src/xrpld/app/tx/detail/DeleteAccount.cpp:160-171; src/xrpld/app/tx/detail/DeleteOracle.cpp:69-76`; `helper_reused_dir_fail_propagates` | tefBAD_LEDGER propagates | verified |
| C50 | `src/xrpld/app/tx/detail/Transactor.h:419-420`; `flow_gate_off_no_effects` | temDISABLED, no effects | verified |
| C51 | `src/xrpld/app/tx/detail/Transactor.cpp:87-93`; `flow_invalid_flag_no_effects` | temINVALID_FLAG, no effects | verified |
| C52 | `src/xrpld/app/tx/detail/DeleteOracle.cpp:41-47`; `flow_no_entry_no_effects` | tecNO_ENTRY, no effects | verified |
| C53 | `src/xrpld/app/tx/detail/DeleteOracle.cpp:38-39`; `flow_no_account_no_effects` | terNO_ACCOUNT, no effects | verified |
| C54 | `src/xrpld/app/tx/detail/DeleteOracle.cpp:69-89`; `flow_success_erases_exactly_the_oracle` | dir_remove, adjust -1, erase_oracle | verified |
| C55 | `src/xrpld/app/tx/detail/DeleteOracle.cpp:59-100`; `never_creates_updates_or_transfers` | no create, field write, or transfer effect | verified |
| C56 | `src/xrpld/app/tx/detail/DeleteOracle.cpp:82-83`; `never_checks_series_contents` | size only; contents unexamined | verified |
| C57 | `src/xrpld/app/tx/detail/DeleteOracle.cpp:29-100`; `result_code_set_is_closed` | closed result set plus format label | verified |
