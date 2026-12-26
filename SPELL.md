# Blood Mirror — the spell

**Status:** Cast

## Purpose

The spell reads one account (account_info) from two independent public nodes, pinned to the same validated ledger, and reports whether the two nodes agree. The spell speaks exactly one method: `account_info`. The methods change nothing on any ledger. The spell stands on the Communion chain: Blood Gate's policy judges the node, the policy configures the transport, and `pkg/http` carries the read that rides POST.

## The law of this spell

Mirror never signs. Mirror never submits. The spell holds no keys. The spell's requests are reads, and reads are all the spell can express: no code path in this spell builds a transaction, a signature, or a submission.

## Stance

- **Stance:** Open — Local.
- **Declared capabilities:** the first-party `pkg/http` package declares Clock, Fs, Net, Process, Random, and Scheduler. This spell's own source adds an Fs read of the policy file, the Clock for the witness line, and Stdio. The declared set is wide because the package's set is wide. The fact is reported, not hidden.
- **Enforced restriction:** three mechanisms bind this spell, and each is named. The Gate judgement runs before the request is built, and a DENY ends the run with no wire contact. The parsed policy becomes the `ClientFetchConfig`, so judge and client read the same document in the same run. The response limit is enforced by `pkg/http` while the body arrives.
- **Stated plainly:** the spell reads only the policy file named in its first argument and queries only the node the policy admits. Those are disciplines of this spell's code. The capability grant itself is the wide one above, and no narrower grant is claimed.

## Protocol

Usage: `blood_mirror <policy-file> <account> [node-a] [node-b]`. The node defaults to `http://s.altnet.rippletest.net:51234/`, a public XRPL testnet node in its plain-HTTP form. The verdict set stands in the source header of `main.blood`, and the protocol block in README.md shows a real run.

- Exit 0 on a rendered result.
- Exit 1 on a Gate denial, a node error, or a transport failure.
- Exit 2 on a shape, policy, or usage error, before any wire contact.

## The rendering

- The pin is the method: the spell reads the account from node A at the validated ledger, takes that ledger's index, then reads both nodes at that exact index. Two reads of one ledger cannot drift apart in time, so any difference is a difference between the nodes.
- Node B is the public testnet Clio server: a different software stack reading the same ledger. Agreement across implementations is stronger evidence than agreement across two builds of one.
- A disagreement is a successful observation, not a failure: the verdict prints agree=false, the differing fields stand named with both values, and the exit code stays 0.
- Both URLs meet the Gate before any wire work. The policy names both hosts and both ports, or the spell does not run.

## Limits

One account, two nodes, three reads per run. The response limit is 262144 bytes at the wire. The request timeout is 20 seconds. Plain HTTP only: `pkg/tls` stays unaudited and unused.

## Failure modes

- A denied node earns no wire contact.
- A malformed argument earns no wire contact and no policy judgement.
- A node error renders in the node's own word. The spell never invents a friendlier one.
- An undecodable reply earns `bad_response`. The spell never renders a partial result as if it were whole.

## Proof tier

The headline proof is a **live two-node read**: the cross-check pins its own control reads from both real nodes to the same ledger and requires the spell's field lines and verdict to match. The lab stages the disagreement the live network did not provide: a doctored Balance on node B's stub must produce agree=false with the field named, at exit 0.

## Communion battery

This spell speaks to COM-03 (destination policy), COM-06 (resource limits), COM-07 (response validation), and COM-11 (execution evidence). This chapter marks no COM gate passed. The battery stands 0/12 until a dedicated qualification run.
