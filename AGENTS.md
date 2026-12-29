# Human-only README

Only humans may edit the root `README.md`. All agents and subagents must
treat it as read-only, including for typo fixes, link updates and formatting.
Exclude it from bulk edits and preserve any human changes in progress.
If it needs an update, flag it for the maintainer.

# Ember swarms for Dragster

When the user authorizes parallel work, use Ember for small questions whose
answers you can check cheaply. Keep the theorem statement, integration, and
final review with the lead. Treat every worker answer as an unverified candidate.

## Dispatch

1. Check `git status -sb`, `git diff --cached --stat`, `git worktree list` and
   `git rev-parse HEAD`. Worktrees start from the commit. Uncommitted edits
   will be missing. Give each worker the expected SHA and require it to check.
2. Split by independent obligations. For TXS, separate the fetch strobe,
   X write inhibit, stack feedback and a search for competing bus drivers.
   For INX, separate carry-in, operands, writeback and flags.
3. With T3, submit one `delegate_task` per question using these fields.
   Each child receives only its own task. Include the relevant files and
   trace coordinates, without credentials or cartridge contents.

```json
{
  "isolation": "worktree",
  "mode": "async",
  "target": {
    "driverKind": "opencode",
    "providerInstanceId": "opencode",
    "model": "opencode-go/muse-ember-1.1"
  },
  "task": "Replace with one bounded assignment and its acceptance test."
}
```

Start with three pilots. Scale in batches of ten when independent checks
keep up. Stay inside the user's ceiling and the runtime limits. Stop adding
workers when review or the checker is the bottleneck. Record task IDs and
read each result with `task_status` on completion. An unset executed-model
field leaves the actual backend unconfirmed.

## Example assignment

> Confirm HEAD matches <sha>. Trace node 1186 back to the TXS decode using
> tools/reset-start.py and the pinned switch data at <path>. Test every
> accepted TXS in <cold trace> using hardware/replay/startup.py for sampling.
> Include stalls and the final wrap. Return the equations, assumptions,
> command, case counts and first counterexample. Use a private scratch file
> and uv run --no-project python. No shared builds, Docker, network, commits,
> pushes or further delegation. Report missing inputs instead of guessing.

## Acceptance

- Read the diff and scripts before running them. Independently enumerate
  incident channels, verify polarity and phase, and check the actual ROM
  offset. Count missed cases. Two agreeing workers can share the same error.
- Look for a witness satisfying all premises together. Flip a relevant node
  or change a claimed result and check that it fails for the intended reason.
  Restore the original and rerun. A replay only tests one history.
- Reuse the existing Rattle lemmas. Review generated propositions for
  circular premises, missing cases, holes, axioms and weakened conclusions.
  Track which assumptions disappeared at the top-level theorem.
- Keep one writer for shared build state. Compare generated inputs by hash
  with the checked tree and run the integrated proof. Commit verified changes
  separately from experiments. Keep scratch traces and ROMs out of Git.
- Benchmark equivalent batches with hyperfine. Report preparation time,
  candidate throughput, accepted results and proof checking time separately.
