# Episode prompt template

This is the shape of every prompt I (the content planner) give you. You paste the filled-in block into a fresh Claude Code session. All permanent rules live in CHANNEL_BIBLE.md, so this stays short and nothing drifts between episodes.

Before you paste it, run `python tools/variety_check.py <episode file>`. It compares the episode with the earlier ones and lists anything that repeats.

---

```text
Read <path-to-shortsforge>\channel\CHANNEL_BIBLE.md first and follow it exactly. Then build this episode. Start with Phase 0 and Phase 1, and STOP after Phase 1.

EPISODE: short-XX-<slug>
TITLE CONCEPT: <5 ... >
SHAPE: <one from SUSPENSE.md, not used in the last 4 episodes>
OWN ANGLE: <one sentence: what this episode adds that a list of facts does not>
TENSION TOOLS: <2 or 3 from SUSPENSE.md, separated by commas>
PLANTED CLUE: <the detail in the first 3 seconds, and what number one makes it mean>
MUSIC RIGHTS: <source and licence>
AI DISCLOSURE: <yes / no, and why>
LENGTH: 44-48 s
VOICE: Narrator - Nicole
MUSIC MOOD: <e.g. slow dark orchestral pulse, deep-sea drone, tense primal drums>, around <BPM range> after fitting
LOOK (all 11 images): <shared palette + lighting, e.g. "cold teal-black water, single hard top light, bioluminescent accents">
IMAGE FOLDER: %USERPROFILE%\Downloads\short-XX\

SCRIPT (one Voicebox call per beat; delivery note in brackets is for you, not for the TTS):
HOOK  (hushed, urgent): "<line>"
#5    (<delivery>): "<line>"
#4    (<delivery>): "<line>"
#3    (<delivery>): "<line>"
#2    (<delivery>): "<line>"
#1a   (<delivery>, 650 ms pause before): "<line>"
#1b   (<delivery>, ends mid-sentence into the loop): "<line ending in ...the loop word>"
Sound tags allowed: <max 2, e.g. [gasp] before "the hairy frog" only>
Pronunciation (TTS text only): <word = respelling>
LOOP: "...<last words>" -> "<first words of hook>", and the sound or action that crosses the cut
Write no more than 2 items as "Number X: name. Fact". Give the others a different entry.

SCENES (time | image | living VFX | foley | HUD badge):
HOOK 0:00-0:03 | flashes of scene_0A, 0B, 0C | punch-zoom flashes + vignette | <sfx> | title slam "<TEXT>"
#5   ... | scene_01 | <camera + element VFX> | <foley> | [ 5 ] <NAME> | <STAT>
     ... | scene_02 | ...
#4   ... | transition: <type> | scene_03 ... | scene_04 ...
#3   ...
#2   ...
#1   ... | 0.35 s RGB glitch + black flash | scene_09, 10, 11 ...

RED-ALERT CAPTION WORDS: <WORD>, <WORD>, ...

NANO BANANA SUBJECTS (you write the full prompts with the bible's formula):
Image 1: <subject + action>
...
Image 11: <subject + action>

PACKAGING:
Title: <= 50 chars
Description (first 125 chars):
Sources: <3 or more links>, then "Images are AI reconstructions."
Hashtags:
Pinned comment: <points at the planted clue>
Thumbnail idea:
```
