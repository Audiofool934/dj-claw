# DJ Claw

DJ Claw is an open-source framework for long-term music taste memory and
agentic music interaction.

It treats music taste as something that accumulates through interaction, not as
a one-shot profile. A DJ Claw agent records listening behavior, conversation,
playlist and queue edits, contextual notes, and generation feedback. It then
distills those signals into personal taste memory and uses that memory to drive
recommendations, playlists, queue control, and music-generation prompts.

```text
interaction -> taste signal -> memory update -> DJ action -> new interaction
```

## Status

This repository starts as a clean public skeleton. The private prototype has
real Spotify, Telegram, generation-backend, and listening-memory code, but that
workspace also contains personal taste data, browser sessions, generated media,
and operational logs. Public code will be migrated here deliberately after it is
sanitized.

## Core Ideas

- **Long-term music taste memory:** store durable preferences, disliked
  patterns, scene associations, taste drift, and memory anchors.
- **Interaction event model:** turn listening, skipping, saving, playlist edits,
  queue edits, ratings, and conversation into structured taste signals.
- **Memory distillation loop:** compress raw events into short-term session
  state, medium-term trends, and long-term taste memory.
- **Music knowledge layer:** combine local library metadata, world knowledge,
  music search, artist relationships, genre history, reviews, and release
  context.
- **Agentic DJ operations:** use memory and knowledge to recommend tracks,
  build playlists, control queues, explain choices, and respond to feedback.
- **Recommendation to generation bridge:** convert taste memory into prompts,
  references, constraints, and revision notes for music-generation systems.

## Initial Scope

The first public surface is infrastructure:

- schemas for taste events and taste memory
- design docs for the taste evolution loop
- privacy boundaries for open-sourcing personal music agents
- adapter interfaces for player/search/generation backends
- a minimal local runtime once the public API settles

Spotify is a useful first backend for playlist and queue control. The framework
should stay backend-neutral so it can support other music services, local
libraries, metadata providers, and generation systems.

## Repository Layout

```text
docs/
  architecture.md    Taste memory and agent loop
  privacy.md         What must stay out of the public repo
schemas/
  taste-event.schema.json
  taste-memory.schema.json
```

## Privacy Boundary

DJ Claw is built around personal music memory, so the public repo must avoid
shipping private data by default. Do not commit OAuth tokens, provider cookies,
browser profiles, generated audio libraries, private listening logs, raw chat
history, personal playlist exports, or production state files.

The goal is to open-source the reusable machinery: schemas, interfaces,
distillation logic, agent loops, tests, and safe examples.

## License

MIT
