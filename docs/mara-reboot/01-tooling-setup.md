# 01 — Tooling Setup (Fresh Start)

This replaces the earlier tooling notes. The old design docs in `docs/mara-gdd/` are kept for reference only; the new game design is in [02-game-directions.md](./02-game-directions.md).

---

## 1. Unreal Engine Skills plugin (Epic Games)

### Verification (done 2026-12-19)

| Check | Result |
|-------|--------|
| Listed in Anthropic's official marketplace (`anthropics/claude-plugins-official`, `.claude-plugin/marketplace.json`) | **Yes**: plugin name `unreal-engine-skills-for-claude-code` |
| Author in the listing | **Epic Games** |
| Source | `https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin.git`, pinned to commit `0e27bde2b55c5d3f6948532f4296aaa3654d8f4b` |
| Homepage | `https://dev.epicgames.com/documentation/unreal-engine/unreal-mcp-in-unreal-editor` |
| What it does (listing text) | Controls the Unreal Editor from Claude Code over MCP, using Unreal's ToolsetRegistry: actors, Blueprints, materials, Niagara, Control Rig, Sequencer, State Trees, widgets, GAS, automation testing and more |

I couldn't open the Epic repository itself from the cloud session (auto mode blocked attaching it), so the check rests on the official marketplace listing above.

### Install: on your Windows PC, not in the cloud session
The plugin drives a running Unreal Editor, so it belongs on the machine that runs Unreal. Inside Claude Code on that PC:

```text
/plugin marketplace add anthropics/claude-plugins-official
/plugin install unreal-engine-skills-for-claude-code@claude-plugins-official
```
The first line is only needed if the official marketplace isn't already added (`/plugin marketplace list` shows it). Restart Claude Code afterwards and run `/mcp` to see the Unreal connection.

---

## 2. Agent team

| Candidate | Status |
|-----------|--------|
| **GameKit.dev** (~21 agents) | **Not found.** `gamekit.dev` and `www.gamekit.dev` don't resolve (no DNS record), so either the name is different or the site is gone. If you find a link or a GitHub repo for it, send it over |
| **Claude Code Game Studios** (`Donchitos/Claude-Code-Game-Studios`) | **Not reviewed yet.** Auto mode blocked attaching the repo to the cloud session, so I haven't read its hooks or agent list. Nothing is installed |

### Hook review checklist (run before installing any agent kit)
Hooks run shell commands automatically on your machine, so read each one before installing:

1. Open `.claude/settings.json` (and any `hooks/` folder) in the repo. List every hook event (`PreToolUse`, `PostToolUse`, `SessionStart`, `Stop`, …) and the exact command each runs.
2. Flag any hook that downloads or runs remote code (`curl … | sh`, `irm … | iex`, `npx` of an unpinned package), sends data to a network host, edits files outside the project, changes git config or pushes, or reads `~/.ssh`, `.env` or credential files.
3. Check `permissions.allow` lists: reject wildcard grants such as `Bash(*)`.
4. Check the agent definitions (`.claude/agents/*.md`): their `tools:` lines should be no wider than each role needs (a writer agent doesn't need `Bash`).
5. Install into the project (`.claude/` in the repo), never globally, so it can be removed by deleting a folder.

### Roles we'd want, whatever kit we use
To map against the kit's actual agent list once it's reviewed:

| Phase | Role | Job on this project |
|-------|------|---------------------|
| Design | Creative/game director | Owns the pillars and the one-page design; says no to scope creep |
| Design | Systems designer | Light, wind/scent, threat and stamina tuning tables |
| Design | Level designer | The vertical-slice route, landmarks, sight lines |
| Design | Narrative/cultural writer | Character, dialogue; prepares material for Maasai consultant review (the agent drafts, people decide) |
| Build | Unreal gameplay programmer (C++/Blueprint) | Player movement, threat AI (StateTree), the light/wind systems |
| Build | Technical artist | Materials, foliage, Lumen/sky setup, performance |
| Build | Audio designer | Spatial audio cues: alarm calls, roars, wind |
| Test | QA/test engineer | Automation tests (Unreal automation framework), playtest scripts |
| Test | Performance profiler | Unreal Insights captures, frame-budget checks |
| Ship | Build/release engineer | Packaging, Git LFS, CI builds |
| Ship | Producer | Milestones, slice scope, task tracking |

---

## 3. Windows PC setup checklist (Unreal + Claude Code + Remote Control)

The cloud session has no GPU and no Unreal, so all of this happens on your PC.

### A. Base tools
- [ ] **Git for Windows**: `winget install --id Git.Git -e` (Claude Code on Windows uses its Git Bash).
- [ ] **Git LFS** (Unreal assets are binary): `git lfs install`.
- [ ] **Claude Code**: in PowerShell, `irm https://claude.ai/install.ps1 | iex`, then run `claude` once and sign in.
- [ ] Check: `git --version`, `git lfs version`, `claude --version`.

### B. Unreal Engine
- [ ] Epic Games Launcher → install **Unreal Engine 5** (the version Epic's Unreal MCP documentation names as supported).
- [ ] Visual Studio 2022 with the "Game development with C++" workload, if you'll write C++.
- [ ] Create the project (Third Person template, C++ or Blueprint) in a short path such as `C:\Dev\MaraHome\` (Windows path-length limits bite Unreal projects in deep folders).
- [ ] In the editor: **Edit → Plugins**, enable **Unreal MCP** (follow Epic's page: https://dev.epicgames.com/documentation/unreal-engine/unreal-mcp-in-unreal-editor), restart the editor, and note the MCP server address it reports.
- [ ] Also enable **Python Editor Script Plugin** (handy for scripted setup).

### C. Project repository
- [ ] In the project folder: `git init`, then add a `.gitignore` for Unreal (`Binaries/`, `Intermediate/`, `Saved/`, `DerivedDataCache/`, `.vs/`).
- [ ] `.gitattributes` for LFS:
  ```text
  *.uasset filter=lfs diff=lfs merge=lfs -text
  *.umap   filter=lfs diff=lfs merge=lfs -text
  *.fbx    filter=lfs diff=lfs merge=lfs -text
  *.png    filter=lfs diff=lfs merge=lfs -text
  *.wav    filter=lfs diff=lfs merge=lfs -text
  ```
- [ ] First commit, then push to a new GitHub repository (keep it separate from `fleeting`, the web app).

### D. Connect Claude Code to Unreal
- [ ] Open a terminal **in the project folder** and run `claude`.
- [ ] Install the Epic plugin (section 1 above). Run `/mcp` and check the Unreal server shows as connected while the editor is open.
- [ ] If it doesn't connect, add it by hand with the address from step B: `claude mcp add --transport http unreal <address-from-Unreal>`, then check `/mcp` again.
- [ ] Smoke test: ask Claude to *"list the actors in the open level"*. It should answer from the live editor.

### E. Remote Control (drive it from the Claude app)
- [ ] With the editor open, in the project folder: `claude remote-control`.
- [ ] Open the Claude app (phone, web or desktop). The PC session appears there; work from it, and commands run on the PC with Unreal.
- [ ] Keep the editor and that terminal open while working; closing either drops the connection.
