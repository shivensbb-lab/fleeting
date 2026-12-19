@AGENTS.md

## MARA (the safari-guide game in mara/, unreal/, docs/mara-*)

Whatever skills are installed, every change to MARA is tested in the sandbox before it's called done or committed:
run `bash mara/tools/test_all.sh` and get `ALL CHECKS PASSED`. Debug failures to the root cause; never skip or weaken
a test to pass. Details and project rules: `.claude/skills/mara-gamedev/SKILL.md`.
