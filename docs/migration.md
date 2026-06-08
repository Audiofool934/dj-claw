# Public Migration

This repository is migrated from a private prototype in stages.

## Current Public Slice

The first migrated slice is safe infrastructure:

- normalized taste-event and taste-memory schemas
- generation prompt, job, rating, and track schemas
- a deterministic event-to-memory distiller
- a memory-to-generation-brief bridge
- synthetic examples
- tests
- privacy and architecture docs

## Held Back From The Public Repo

The private prototype contains useful work that is intentionally not migrated
yet:

- OAuth tokens, Telegram bot tokens, provider sessions, and browser profiles
- real listening history, ratings, chat context, and curated personal memory
- generated audio, artwork, sidecars, and local SQLite libraries
- production queue state, worker logs, screenshots, and runtime artifacts
- provider-specific automation that needs a cleaner adapter boundary

## Migration Rule

Every migrated file should answer three questions:

1. Does it contain account credentials, session state, or private listening data?
2. Does it depend on a private path, private chat id, generated media, or a
   logged-in browser profile?
3. Can it run against synthetic examples without external writes by default?

If the answer to the first two questions is yes, keep it private. If the answer
to the third is no, refactor before migrating.

## Next Candidate Slices

- provider-neutral player, playlist, search, and generation adapter protocols
- local SQLite store for synthetic library data
- dry-run-first command router
- web control-room demo backed only by synthetic fixtures
- explicit provider adapters after secrets and writes are fully isolated
