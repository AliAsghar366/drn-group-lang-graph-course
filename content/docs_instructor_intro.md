# Welcome, Instructor

## How to use this handbook
Each day chapter gives objectives, a 180-minute plan, lab facilitation notes, misconceptions to listen for, troubleshooting, and a **slide-by-slide script** taken from the speaker notes of the deck (so the handbook and slides cannot disagree). Answers to every quiz are in *Quiz_Answer_Key.pdf*.

## Teaching philosophy
"Explain it like I'm five; engineer it like a professional." Every major concept uses the same arc: an everyday analogy → plain-English explanation → picture → definition → architecture diagram → code → line-by-line walkthrough → real output → real-world use → common mistakes → debugging demo → knowledge check. Don't skip the analogy slides; they are what makes the code slides land.

## Before the course
1. Install per the Setup Guide on **your** machine and run `pytest -q` inside `langgraph_masterclass/` (expect all tests green).
2. Send learners the Setup Guide a week early; ask them to run the verify step.
3. Skim every deck once with notes on. Rehearse the debug demos (Days 1, 2, 3, 4, 5).
4. Decide your policy for sharing `instructor/solutions/` (recommended: after the lab ends).

## Running a day
- **One main lab a day (75 min, pairs).** The other labs are short demos inside the teaching blocks or optional homework; the plan and the optional track are in `docs/TEACHING_PLAN.md` and `docs/OPTIONAL_TRACK.md`.
- **The running example:** the decay lab assistant (`common/decay.py`). Connect each new idea to it.
- **Pace:** the time plan is tight. If you are behind, cut the second walk-through, not the lab.
- **Predict-then-run:** before each *Run it* slide, ask learners to predict the output.
- **Pairs:** during labs, pair learners; rotate drivers every 15 minutes.
- **Slide notes:** progressive "build" slides (walkthrough 1/3, 2/3, 3/3) replace animations; the decks use a fade transition between slides. PowerPoint-native animation timelines are not used.
- **Code on slides** is extracted from the tested lab files; if a lab changes, rebuild the decks.

## Rendering notes
Decks were verified in LibreOffice renders. A few code slides with long lines use smaller type (10–12 pt) to avoid truncation; use the wide-view layout or zoom the lab file in your editor for those. Check the decks in your own PowerPoint before teaching.
