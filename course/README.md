# Course scripts (teleprompter)

Prompter-ready narration for **NightWatch: Build a 24/7 AI Security Engineer for Kubernetes**, written in Emmanuel Naweji's first-person voice.

- `part1/`: The Night Watch on Your Laptop (Modules 1–6)
- `part2/`: The Production Castle (Modules 7–12)

## How to read a section

Each `## S<module>.<lesson>.<section>` has a **presenter card** (surface, what to prepare, the learner checkpoint, the two common "stuck" errors) and a **Script**.

- Cues in `[BRACKETS]` are not spoken: `[FACE]`, `[TERMINAL]`, `[VS CODE: file]`, `[IPAD]`, `[ZOOM: what]`, `[POP: words]`, `[BUILD: step]`, `[RECALL: question]`, `[YOU DO: step]`, `[CHECKPOINT: ...]`, `[DEMO: what appears]`, `[pause]`, `[ADVANCE]`.
- Every section is 500–700 spoken words (5–7 minutes at 100 WPM). Check with `python3 scripts/count-words.py --table`.
- `[ADD: ...]` = a real detail only Emmanuel can supply. `[VERIFY: ...]` = check before recording. Numbers with `*` are practice targets.

## Before recording
Lock the scripts, then follow `docs/course/recording-day.md`. Lesson sheets: `docs/lessons/`. Blueprint with exact minutes: `docs/course/blueprint.md`.
