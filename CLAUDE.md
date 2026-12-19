@AGENTS.md

## MARA (the safari-guide game in mara/, unreal/, docs/mara-*)

Whatever skills are installed, every change to MARA is tested in the sandbox before it's called done or committed:
run `bash mara/tools/test_all.sh` and get `ALL CHECKS PASSED`. Debug failures to the root cause; never skip or weaken
a test to pass. Details and project rules: `.claude/skills/mara-gamedev/SKILL.md`.

### The game-dev skill: use all of it, sandbox first

Game-dev skill: **`<GAME_DEV_SKILL>`** (placeholder: Shiv will send the link; put its real name here when it's
installed). Once it's installed, every Claude session working on MARA (cloud or on Shiv's PC):

1. **Uses everything the skill offers, for all MARA work**, not only testing and debugging: its agents, workflows,
   planning, design, code, review, asset and engine tools, whatever fits the task. Check what it provides at the start
   of a session.
2. **Runs code in a sandbox first**, before it's called done, committed or put into the real project:
   `bash mara/tools/test_all.sh` (`ALL CHECKS PASSED`) always; on Shiv's PC also a real Unreal build (*Development
   Editor*) and, for gameplay changes, a Play-In-Editor run.
3. **Keeps Shiv's rules on top.** If the skill says otherwise, his standing rules (`.claude/skills/mara-gamedev/SKILL.md`)
   and the sandbox tests win. The skill doesn't get to buy, sign up, accept licences or push anywhere but the branch.
