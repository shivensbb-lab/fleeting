# 04 — Agent Team: Claude Code Game Studios Review & Plan

Reviewed **Donchitos/Claude-Code-Game-Studios** at commit `abc0de79` (2026-11-09), MIT licence, on 2026-12-19. **Nothing has been installed.** This is a read-only review.

## 1. What it is
A project template that sets up Claude Code as a game studio: **49 agents** (`.claude/agents/`), **78 skills** (slash commands such as `/start`, `/vertical-slice`, `/qa-plan`, `/release-checklist`), **18 hook scripts**, and engine profiles for Godot, Unity, Unreal and Web. You copy it in as the base of your game project, not as a global install. It needs **Git (Git Bash on Windows) and Python 3**; without Git Bash its hooks switch themselves off and say so.

## 2. Hook review

| Event | Script(s) | What it does | Verdict |
|-------|-----------|--------------|---------|
| SessionStart | `session-start.sh`, `detect-gaps.sh` | Prints project status, finds missing docs. Also runs `update-check.sh` (below) | OK |
| SessionStart (via session-start) | `update-check.sh` | **The only network call in the hooks:** a GET to `api.github.com/repos/Donchitos/Claude-Code-Game-Studios/releases/latest` (curl or wget, 10 s timeout), cached in `~/.cache/claude-code-game-studios/`. Prints an "update available" line only. Sends no project data | OK. Turn off with `updates.check: false` if you want no network at all |
| PreToolUse Bash/PowerShell | `validate-commit.sh`, `validate-push.sh` | Checks commit contents and push targets (for example, warns before pushing to release branches) | OK: guard rails |
| PreToolUse Write/Edit | `validate-registry.sh`, `validate-write.sh` | Checks writes against the project's rules | OK |
| PreToolUse Read | `validate-read.sh` | Stops very large unranged reads to save tokens | OK |
| PostToolUse Write/Edit | `validate-assets.sh`, `validate-skill-change.sh` | Asset naming/format checks; checks edits to skills | OK |
| Notification | `notify.sh` | Windows balloon notification through `powershell.exe` (message cut to 200 chars, quotes escaped) | OK |
| PreCompact / Stop | `pre-compact.sh`, `session-stop.sh` | Saves session state before compaction or at the end | OK |
| SubagentStart/Stop | `log-agent.sh`, `log-agent-stop.sh`, `validate-agent-artifact.sh` | Logs agent runs and checks their output files | OK |

**Searched all 18 hook scripts and the status line** for downloads piped to a shell, `eval` of outside input, base64 tricks, reads of `~/.ssh`, `.env` or credentials, `git config` changes and pushes. **Found none.** The one `eval` (in `update-check.sh`) only compares version numbers.

**Permissions** (`.claude/settings.json`):
- **allow:** only the kit's own helper scripts (`bash .claude/scripts/…`), `pytest` and `dir`. No wildcard grants like `Bash(*)`.
- **deny:** `rm -rf` in every spelling, force-push, `git reset --hard`, `git clean -f`, `sudo`, `chmod 777`, reading or editing `.env*`, and **editing `.uasset`/`.umap`** (good for Unreal: those binary files must only be changed inside the editor).

**Agent tool access:** designers and writers get only Read/Write/Edit (+ web search for directors). `Bash` is given only to programmers, tech art, QA, the producer and release roles. That's a sensible least-privilege split.

**Verdict: safe to adopt**, with these notes:
- It runs `bash` and Python on your PC whenever Claude uses a tool; that's its purpose.
- It contacts GitHub once per session unless `updates.check` is set to `false`.
- Its **Unreal profile has no run/build/test commands filled in** (`engines.tsv` shows `-`), so `/setup-engine` will need your Unreal paths.

## 3. The team for the safari-guide simulator
The kit has 49 agents. These are the ones worth using; the Godot and Unity specialists are skipped, and so are networking/live-ops for now.

### Design
| Agent | Job on this game |
|-------|------------------|
| `creative-director` | Owns the vision: a 1:1 Mara, the guide fantasy, ethical guiding. Says no to scope creep |
| `game-designer` | Core loop: game drives, sightings, guests, career |
| `systems-designer` | Animal behaviour rules, the disturbance/stress system, weather and time of day |
| `economy-designer` | Tips, lodge reputation, upgrades, certification progress |
| `world-builder` | The real geography: rivers, plains, escarpment, the home-conservancy area (works from doc 03) |
| `level-designer` | Drive routes, sighting hot spots, the vertical-slice area |
| `narrative-director` + `writer` | Guests, guide characters, radio chatter. **Drafts only**: Maasai consultants approve |
| `ux-designer` | Camera/photo UI, radio, field journal, a minimal HUD |

### Building (Unreal)
| Agent | Job |
|-------|-----|
| `technical-director` + `lead-programmer` | Architecture, code standards, reviews |
| `unreal-specialist` | Engine-level calls: World Partition, Nanite, Lumen, PCG, Water |
| `ue-blueprint-specialist` | Blueprint gameplay and quick iteration |
| `ue-gas-specialist` | Guest and animal stats (comfort, fear, stress) as Gameplay Ability System attributes |
| `ue-umg-specialist` + `ui-programmer` | In-game UI (Unreal's UMG) |
| `gameplay-programmer` | Vehicle, sightings, photography, guests |
| `ai-programmer` | Wildlife AI (StateTree), herds, predator hunts |
| `technical-artist` | Megascans/Blender materials, foliage, lighting, performance (pairs with doc 03 §4) |
| `art-director` | Look and feel against the reference photos |
| `audio-director` + `sound-designer` | The soundscape: dawn chorus, roars, wind, the radio |
| `prototyper` | Fast throwaway tests (vehicle feel, sighting scoring) |
| `tools-programmer` | Editor tools: terrain import, asset validation |

### Testing
| Agent | Job |
|-------|-----|
| `qa-lead` + `qa-tester` | Test plans, playtest scripts, bug triage |
| `performance-analyst` | Frame budget: huge landscape, herds, grass |
| `accessibility-specialist` | Subtitles, colour-blind modes, controls |

### Shipping
| Agent | Job |
|-------|-----|
| `producer` | Milestones and sprints (`/sprint-plan`, `/milestone-review`) |
| `devops-engineer` | Git LFS, build machine, CI |
| `release-manager` | Packaging, store builds (`/release-checklist`, `/launch-checklist`) |
| `localization-lead` | Later: Swahili, Maa terms in UI, other languages |

**Count: about 30 agents in use**, but not all at once. Start the vertical slice with roughly 10: creative-director, game-designer, systems-designer, world-builder, unreal-specialist, gameplay-programmer, ai-programmer, technical-artist, qa-lead and producer.

## 4. How to adopt it (on your Windows PC)
1. Finish the setup checklist in [01-tooling-setup.md](./01-tooling-setup.md) §3 (Git for Windows, Python 3, Claude Code, Unreal + Unreal MCP).
2. Start the Unreal project, then bring the kit's `.claude/` folder, `CLAUDE.md` and `project.yaml` into the project root (follow its README "Getting Started" section; read `UPGRADING.md` if merging into an existing project).
3. Optional: set `updates.check: false` in `project.yaml` if you don't want the GitHub update check.
4. In Claude Code: run `/start`, then `/setup-engine` and choose Unreal (fill in the build/test commands it asks for), then `/vertical-slice`.
5. Keep the Epic Unreal plugin installed alongside it: the kit's agents plan and write the code, and Epic's MCP tools act inside the editor.
