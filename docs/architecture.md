# Architecture

DJ Claw models a personal music agent as a taste evolution loop.

```text
interaction
  -> taste event
  -> session state
  -> distilled memory
  -> DJ action
  -> new interaction
```

## Layers

### 1. Interaction Capture

Capture events from player controls, playlist changes, queue edits, search,
conversation, and generation feedback.

Useful signals include:

- played, skipped, repeated, saved, removed, or replayed tracks
- queue insertions, deletions, and reorderings
- playlist additions, removals, sequencing decisions, and crate edits
- explicit ratings and natural-language feedback
- scene notes such as work, late night, walking, party, focus, recovery
- generation feedback such as keep, revise, reject, and what to change

### 2. Taste Event Normalization

Normalize raw interactions into portable events. A taste event should separate:

- the musical object
- the user action
- the context
- the inferred taste signal
- the confidence of that signal
- the source that produced it

This lets a Spotify queue edit, a local-library skip, and a conversation note
all feed the same memory system.

### 3. Memory Distillation

Raw events are too noisy to use directly. DJ Claw should distill them into:

- **Session state:** what the user seems to want right now.
- **Medium-term trends:** current lanes, recent obsessions, fading interests.
- **Long-term taste memory:** stable preferences, disliked patterns, emotional
  anchors, artist and genre relationships, and recurring scenes.

The distillation step should keep provenance so the agent can explain why it
believes something.

### 4. Knowledge and Search

Taste memory becomes stronger when it is connected to broader musical context:

- artist, producer, label, and scene relationships
- genre history and adjacent scenes
- new releases, reviews, live versions, covers, remasters, and samples
- lyrics, soundtrack use, cultural context, and critical reception
- local library metadata and user-owned archives

Search should be used to refresh volatile knowledge and discover candidates.
Stable knowledge can be cached and cited internally.

### 5. DJ Actions

The agent turns memory into action:

- recommend tracks with grounded reasons
- build and revise playlists
- manage a playback queue
- explain transitions and sequencing choices
- ask focused follow-up questions only when needed
- generate prompts or revision notes for music-generation systems

The agent should preserve a human-in-the-loop path for destructive or external
actions such as playlist rewrites, public publishing, paid generation, or
messages sent from a user's account.

## Backend Interfaces

DJ Claw should expose small adapter boundaries instead of binding the core to
one provider:

- player control adapter
- playlist adapter
- queue adapter
- metadata/search adapter
- lyrics/context adapter
- generation adapter
- memory store adapter

Spotify can be the first player and playlist backend. The core taste memory
system should run without Spotify.

## Design Principle

The durable product is the taste memory infrastructure. Music playback,
playlist control, search, and generation are tools that act on that memory.
