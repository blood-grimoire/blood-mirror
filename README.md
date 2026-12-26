<p align="center"><img src="assets/logo.png" alt="Blood Mirror" width="280"></p>

# Blood Mirror

**Status:** ✅ CAST — built and verified 2026-12-25
**Stance:** Open — Local. **Capabilities:** the first-party `pkg/http` package's declared set (`Clock`, `Fs`, `Net`, `Process`, `Random`, `Scheduler`) plus this spell's own `Fs` read of the policy file, the `Clock`, and `Stdio`.
**Writing:** the Ledger writing, cast on the Communion chain. Mirror speaks to COM-03, COM-06, COM-07, and COM-11. No COM gate is marked passed by this chapter; the battery stands 0/12.

The spell reads one account (account_info) from two independent public nodes, pinned to the same validated ledger, and reports whether the two nodes agree. The spell speaks exactly one method, `account_info`. **The spell never signs. The spell never submits.** No code path in this spell builds a transaction.

## Protocol

```
$ blood_mirror fixtures/policy-testnet.txt r4p5dvZ9qg4Uy5Ct8GZFDkqmvam52rvEML
MIRROR account=r4p5dvZ9qg4Uy5Ct8GZFDkqmvam52rvEML node_a=http://s.altnet.rippletest.net:51234/ node_b=http://clio.altnet.rippletest.net:51233/ ledger_index=794979
MIRROR_FIELD balance a=98999990 b=98999990 same=true
MIRROR_FIELD sequence a=792138 b=792138 same=true
MIRROR_FIELD owner_count a=0 b=0 same=true
MIRROR_FIELD flags a=0 b=0 same=true
MIRROR_VERDICT agree=true
WITNESS node=http://s.altnet.rippletest.net:51234/ ledger_index=794979 retrieved_unix=1798243420 validated=true
```

The full verdict set and the failure modes stand in [SPELL.md](SPELL.md) and in the source header of `main.blood`.

## Proof tier

The headline proof is a **live two-node read**: the cross-check pins its own control reads from both real nodes to the same ledger and requires the spell's field lines and verdict to match. The lab stages the disagreement the live network did not provide: a doctored Balance on node B's stub must produce agree=false with the field named, at exit 0.

## Caller

`mirror.py` is the independent cross-check. It ports the render to Python and runs the Blood binary against the lab double and against the live testnet node with a non-Blood control.

- `python3 mirror.py check` — every line must read AGREE

## Receipts (2026-12-25)

- `blood check` ok · `blood lint` 0 findings · `blood test` **3 of 3**
- Binary: `blood_mirror`, 1,819,072 bytes, native ELF
- Lab run: two Blood Mock stubs served the recorded account_info; the spell agreed with itself across both, then named a staged Balance disagreement (a=98999990, b=777777) with agree=false at exit 0
- Live run: the spell read the quiet fixture account from the live rippled node and the live Clio server, pinned to ledger 794979, and all four fields agreed; the cross-check's pinned controls from both nodes matched the spell's field lines
- Cross-check: `mirror.py check` — **AGREE** on all 4 cases

## The law

Blood is an early pre-alpha language. Nothing in this org touches keys, payments, or production systems. Every spell declares its reach in its own source, and the compiler enforces the declaration. A manifest describes intent. Only the compiler, the execution environment, and independent tests enforce it.

*Agents bound by Blood.*
