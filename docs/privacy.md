# Privacy

DJ Claw is a personal music agent. Its most valuable input is also its most
sensitive input: long-term taste memory.

## Do Not Commit

- OAuth tokens, API keys, refresh tokens, provider secrets, or bot tokens
- browser profiles, cookies, cache directories, or session snapshots
- private listening history, raw ratings, chat logs, and personal memory files
- local generated audio libraries or sidecar metadata tied to a private account
- production queue state, worker logs, screenshots, or operational artifacts
- private playlist exports unless they are deliberately cleaned examples

## Public Examples

Use synthetic examples for tests and docs. Example taste profiles should look
real enough to exercise the system, but they must not encode a real person's
private listening history.

## Adapter Safety

Adapters should be dry-run first where possible. External writes such as
playlist rewrites, queue changes, public publishing, or paid generation should
require explicit confirmation from the caller.

## Memory Safety

Memory objects should keep provenance and confidence. The agent should be able
to distinguish:

- explicit user feedback
- inferred behavior
- one-off session context
- durable preference
- weak guess
- stale signal

This makes the agent easier to correct and reduces the chance that an old or
misread signal becomes permanent.
