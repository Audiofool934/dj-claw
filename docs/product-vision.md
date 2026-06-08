# Product Vision

DJ Claw starts from a simple claim: music taste is memory.

A useful music agent should learn from the long arc of a person's listening:
what they replay, what they skip, what they add to a playlist, what they remove,
what they say in conversation, what contexts change the answer, and what they
want to hear next after a recommendation succeeds or fails.

## Human-Centered Taste

The user is the center of the system. Provider metadata, search, reviews,
artist relationships, genre history, and generation backends are useful only
when they help the agent understand and serve that person's taste.

The framework should support:

- durable taste memory rather than one-shot preference forms
- contextual listening scenes such as focus, walking, late night, party, study,
  commute, recovery, or crate-building
- explicit corrections and weak inferred signals with different confidence
- explanations grounded in memory and music knowledge
- music generation prompts that preserve taste continuity across takes

## Recommendation And Generation

Recommendation and generation should share the same taste substrate.

For recommendation, DJ Claw uses taste memory plus world knowledge to find and
sequence existing music.

For generation, DJ Claw turns taste memory into briefs: style direction,
negative constraints, references, scene context, revision notes, and risk notes.
The framework should stay backend-neutral so the same memory can drive local
models, hosted generation APIs, manual studio work, or future systems.

## Open-Source Value

The reusable part is not a private playlist or a single provider adapter. The
reusable part is the loop:

```text
capture -> normalize -> distill -> retrieve/search -> act -> learn
```

That loop can support many surfaces: a local player, Spotify, a Telegram or
Discord bot, a web control room, a music-generation studio, or a personal
archive.
