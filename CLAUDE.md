@AGENTS.md

## MARA (the safari-guide game in mara/, unreal/, docs/mara-*)

Whatever skills are installed, every change to MARA is tested in the sandbox before it's called done or committed:
run `bash mara/tools/test_all.sh` and get `ALL CHECKS PASSED`. Debug failures to the root cause; never skip or weaken
a test to pass. Details and project rules: `.claude/skills/mara-gamedev/SKILL.md`.

### The game-dev skill: use all of it, sandbox first

Game-dev skills: **awesome-gamedev-agent-skills** (github.com/gamedev-skills/awesome-gamedev-agent-skills, Apache-2.0),
installed as Claude Code plugins: `unreal` (unreal-cpp-gameplay, unreal-blueprints, unreal-behavior-trees,
unreal-niagara, unreal-enhanced-input, unreal-packaging), `disciplines` (game-ai, performance-optimization,
procedural-gen, save-systems, camera-systems, game-ui-ux, audio-design, level-design...) and `router`. Install steps:
doc 10 step 1. For any MARA game-development task, read `.claude/skills/mara-gamedev/SKILL.md` first, then load the
`router` skill and follow the skill it points to. Once installed, every Claude session working on MARA (cloud or on
Shiv's PC):

1. **Uses everything the skill offers, for all MARA work**, not only testing and debugging: its agents, workflows,
   planning, design, code, review, asset and engine tools, whatever fits the task. Check what it provides at the start
   of a session.
2. **Runs code in a sandbox first**, before it's called done, committed or put into the real project:
   `bash mara/tools/test_all.sh` (`ALL CHECKS PASSED`) always; on Shiv's PC also a real Unreal build (*Development
   Editor*) and, for gameplay changes, a Play-In-Editor run.
3. **Keeps Shiv's rules on top.** If the skill says otherwise, his standing rules (`.claude/skills/mara-gamedev/SKILL.md`)
   and the sandbox tests win. The skill doesn't get to buy, sign up, accept licences or push anywhere but the branch.
4. **Puts `game-visuals` at the core.** Every MARA task that touches the look (lighting, Lumen with hardware ray
   tracing, DLSS, sky and sun, materials, water, dust and rain, atmosphere, the placeholder demo) starts from the
   `game-visuals` skill (in the `disciplines` plugin), together with the router and the other skills that fit, never
   instead of them. It must keep Shiv's "ray tracing and DLSS" requirement: verify hardware RT is really running (RHI,
   settings, a GPU capture), not just a Lumen checkbox, and compare the same route, time of day and seed before and
   after a change.
5. **Doesn't use `game-loop`, `prototype-fast` or `game-jam`** (the `workflows` bundle, not installed). They take
   creative ownership and play/edit on their own; MARA's design is Shiv's. `create-game-assets` must not call paid
   image APIs. The skills target UE 5.9: where they differ from the engine version in Shiv's `.uproject`, his version
   wins.
