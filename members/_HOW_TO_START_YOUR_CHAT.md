# How the team uses Claude (same for A, B and C)

## One-time setup (C, Day 1, 10 minutes)
1. On claude.ai create a **Project** named "Concept Bridges" and invite A and B (or share the same account only if you all agree).
2. Paste `claude_project/PROJECT_INSTRUCTIONS.md` into the Project instructions box.
3. Upload to the Project knowledge: `claude_project/PROJECT_CONTEXT.md`, `docs/DECISIONS.md`, `docs/TEAM_SPLIT.md`, `docs/FILE_CONTRACTS.md`, `docs/PLAN_28NOV_10DEC.md`, `docs/DICTIONARY_GUIDE.md`, `docs/RESCUE_LADDER.md`, `src/config.py`.
   After your final run also upload `results/eval_global.csv`, `results/eval_louo_summary.csv`, `results/audit.csv` so answers use YOUR numbers.
4. Re-upload a file whenever it changes (DECISIONS.md and config.py especially).

## Every member, every task
1. Open a NEW chat inside the Project for each task and name it "A-day2-dictionary", "B-day3-rating", "C-day4-app"...
2. First message = the starter prompt in your member file, with today's date.
3. Paste real outputs (errors, tables) into the chat. Never ask Claude to "remember" or "guess" a number.
4. Ask for explanations: "explain this function line by line", "ask me 3 questions about what we just did". The oral exam is individual in practice: you must understand your part.
5. When a result is final: save the file at the agreed path, commit, and post one line in the group chat.
6. If Claude suggests changing a threshold, a column name, a file format or the dictionary rules: STOP, ask the group, update DECISIONS.md and config.py together.

## Good prompts
- "I am member B, day 3. Here is the output of `make run` (paste). What does the table `eval_global.csv` say, in simple words, and what should I write in the report? Do not invent numbers."
- "Explain `prereq_pair_labels` to me as if I must present it tomorrow. Then ask me 3 questions."
- "Here is my paragraph for the report section 8 (paste). Check every claim against these result tables (paste)."

## Bad prompts (do not)
- "Write the whole report." (you will not be able to defend it)
- "Make the results better." (never tune until the metric looks good; fix data quality instead and say what you changed)
