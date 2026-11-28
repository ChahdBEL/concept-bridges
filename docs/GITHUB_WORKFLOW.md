# GitHub workflow (simple, no conflicts)

## One-time setup (C, Day 1, 15 minutes)
```bash
git init && git add . && git commit -m "C: starter repository"
git branch -M main
git remote add origin https://github.com/<user>/concept-bridges.git      # create the empty repo on github.com first
git push -u origin main
```
Add A and B as collaborators (Settings -> Collaborators). Everybody then: `git clone <url>`, `pip install -r requirements.txt`, copy the 2 CSV into `data/raw/` (never committed), `make test`.

## Branches (one per member, nobody edits another member's files)
A `git checkout -b data` | B `git checkout -b mining` | C `git checkout -b app`

## Daily routine
```bash
# morning
git checkout main && git pull
git checkout <your-branch> && git merge main
# work, then
git add <your files only>
git commit -m "A: dictionary v2, +45 concepts"        # message starts with your letter
git push origin <your-branch>
# evening: open a Pull Request on GitHub -> another member reads it -> merge into main
```

## Rules that prevent every conflict we know
1. Edit only the files you own (docs/TEAM_SPLIT.md). If you need a change in someone else's file, ask in the chat.
2. `src/config.py` and `docs/DECISIONS.md` change together, by agreement of the 3, in one commit.
3. Notebooks: `pip install nbstripout && nbstripout --install` once, so outputs do not create conflicts. The final run notebook (06) is executed once at the end.
4. What is committed: `src/`, `app/`, `notebooks/`, `docs/`, `scripts/`, `data/concept_dictionary.csv`, `artifacts/`, `results/`, `figures/`. What is NOT: `data/raw/*`.
5. After changing the dictionary or config: `make run`, check `make test`, commit the changed `artifacts/` and `results/` in the SAME pull request (otherwise the deployed app shows old results).
6. Never force-push. Never commit passwords or a `.env` file.
7. Tags: `git tag v1-core` at Checkpoint 2 (Fri 4 Dec); `git tag v-final` at code freeze (Tue 8 Dec); `git push --tags`.

## If you have a merge conflict
Stop. Do not choose randomly. Send a screenshot to the group chat; the owner of the file resolves it.
