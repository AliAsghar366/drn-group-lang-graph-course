# Course decisions (defaults until settled with Dr Sheharyar)

Six questions were left open in the teaching plan. Each default below is the least committal choice and is easy to switch.

| # | Question | Default in this repo | How to switch |
|---|---|---|---|
| 1 | Format: online course, workshop or summer school? | Seven 3-hour sessions plus self-paced Day 0. The same material works live or recorded. | For an online course, make the Day 7 capstone a one-week project and record the teaching blocks. Nothing in the code changes. |
| 2 | Audience: physics students only, or also research students who code? | Physics students are the core audience; the original developer material stays as short demos and the optional track. | For a coding-strong group, teach from `docs/OPTIONAL_TRACK.md` as well and skip Day 0. |
| 3 | Running example | Radioactive decay ("lab assistant"), with a particle-in-a-box stretch on Days 4 and 5. | Replace `common/decay.py` and `common/data/` with another domain; the labs only call its functions. |
| 4 | Live models for demos | Fully offline: every lab uses the scripted model. Live mode stays available (`LLM_MODE=live`, see `docs/SETUP_GUIDE.md`) but is not required. | Set `LLM_MODE=live` and a provider key on the instructor's machine for one demo a day. Tests stay offline. |
| 5 | Assessment | Ungraded daily checks plus a capstone demo. The original weights (quizzes 20 %, assignments 30 %, capstone 50 %) are kept for a certificate course. | Use the weights in `content/docs_overview.md` when grades are needed; the quizzes and rubric are unchanged in form. |
| 6 | Which optional track to keep | Both kept, nothing deleted: web API and deployment (Day 5) and security (Day 6). | Drop a track by removing its rows from `docs/OPTIONAL_TRACK.md`; the files can stay. |

The per-day changes themselves are in `content/meta/dayNN.py` (a block at the end of each file marked "Teaching plan v2") and in the slide specs `content/dayNN.py`. Deleting a meta block restores that day's original README, time plan and assignment.
