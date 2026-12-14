# Observe a frozen scenario

Use [analysis_watch.py](../scripts/analysis_watch.py) for closed-bar replay and prospective observations under the [watch contract](analysis-watch-contract.v1.json). Supply one explicit candidate, anchor, inventory, target and evidence. Keep these fixed. Only add closed bars of the same identity and advance the evaluation cutoff. Discovery is a separate task.

## Historical rehearsal

```sh
python -B scripts/analysis_watch.py replay --input assets/analysis-watch-synthetic-input.json --updates assets/analysis-watch-synthetic-updates.json --horizon 6
```

The [input](../assets/analysis-watch-synthetic-input.json) and [updates](../assets/analysis-watch-synthetic-updates.json) are synthetic controls. Look at the initial exclusions, decisions at each receipt, activation, event order, missing entry bars and final state. A historical close timestamp used as availability is a simulation assumption. No trade or live observation is established.

## Prospective observation

Use a fresh directory, a trustworthy current clock, `observed_receipt` data and actual source receipts. Choose 1 to 60 trigger bars at M1, M5, M15 or H1. Use a request containing `analysis_input` and `horizon_bars`. Finish recording before the next trigger close. Its candle may already be open. Never inspect a partial candle or backdate a decision.

```sh
python -B scripts/analysis_watch.py record --directory OBSERVATION --input REQUEST.json
python -B scripts/analysis_watch.py verify --directory OBSERVATION
python -B scripts/analysis_watch.py settle --directory OBSERVATION --input RECEIPTS.json
python -B scripts/analysis_watch.py verify --directory OBSERVATION
```

Settle only after the observation window closes. Supply `series`, `received_at` and `source_receipts` with actual `received_at` and `source_sha256` for the source artifacts. Preserve the originals externally. The verifier checks internal integrity and reproduces the analysis using the recorded engine version. It cannot authenticate a feed or a computer clock. Retain the original engine and contracts to verify older journals.

## Interpret the events

- Check `initial_exclusions` before counting expirations. A previously ready, already invalidated or otherwise ineligible setup cannot supply a new activation.
- Read `confirmed_at` as a geometry timestamp. Activation requires a new eligible decision. Use `activation.usable_at` for the first observation. Keep late context retrospective.
- A temporary stale frame can suspend an active observation. Resume only after fresh evidence restores readiness. Distinguish lost context from a delay. A target in a bar that began before activation, or during suspension, cannot establish post-activation use.
- Distinguish `target_gap` from `target_touch`. Preserve ambiguity when order within a bar is unknown. A missing interval prevents a complete prospective outcome. Never replace the target after a reach.

[observation_journal.py](../scripts/observation_journal.py) compares a single future M1 close with a predeclared band. See the [template](forward-observation-template.json) and [evidence](forward-observation-evidence.json). [scenario_journal.py](../scripts/scenario_journal.py) evaluates predeclared M1 threshold events over a bounded future window. Keep both diagnostics separate from engine-linked activation and trade performance.
