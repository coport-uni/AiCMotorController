# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working
with code in this repository.

## Shared conventions

The project-wide ruleset lives in the `CommonClaude` submodule and is
imported here in full:

@external/CommonClaude/CLAUDE.md

Read that file first. The sections below are **project-level
additions**. Where they disagree with the shared ruleset, the more
specific rule here wins (shared §1 Rule Priority). Everything not
mentioned below applies unchanged, in particular §1.1 No File Deletion,
§2 Project README, Debug File Management, Task Management, the
Verification Gate, Commit Messages, Branching and Pull Requests.

Enforcement hooks are configured in
[.claude/settings.json](.claude/settings.json). Most point at the
scripts under `external/CommonClaude/.claude/hooks/`, so updating the
submodule updates them. One hook is local to this repository:

| Hook | Tools | Enforces |
|---|---|---|
| [.claude/hooks/pre-shell-delete-guard.sh](.claude/hooks/pre-shell-delete-guard.sh) | Bash, PowerShell | Shared §1.1: blocks `rm`, `Remove-Item`, `git clean`, `git rm`, `shutil.rmtree` and similar deletion commands. |

The guard matches command text, so a commit message that mentions a
deletion command is blocked too; pass such text with `git commit -F`.

### Updating the shared ruleset

```sh
git submodule update --remote external/CommonClaude
git add external/CommonClaude
git commit -m "chore(claude): update CommonClaude submodule"
```

A fresh clone needs `git submodule update --init --recursive`, otherwise
`external/CommonClaude/` is empty and every hook fails.

---

## 1. Project overview

Controlling an Autonics AiC-D series closed-loop stepper motor
controller from a host PC through a SystemBase sLAN_all
serial-to-Ethernet gateway.

| Path | Contents |
|---|---|
| `docs/slan_all/` | sLAN_all manuals, SGConfig setup screenshots, package inserts. |
| `docs/aic_d/` | AiC-D manuals, CAD, vendor AiC_Library (Windows DLL). |
| `docs/aic_mt/` | AiC-MT manual and ACSMotion SDK; its manual lists the full Modbus parameter map. |
| `utils/` | Vendor tools: SGConfig, COM Redirector, TestView installers. |
| `claude_test/` | One-off probe scripts and logs (shared §3 scratch area). |
| `packages/` | `aic_driver` (motor driver) and `lerobot_robot_aic_oht` (LeRobot plugin). |
| `external/lerobot/` | LeRobot submodule, pinned to v0.7.0. Never edit; install it editable into `.venv`. |
| `external/CommonClaude/` | Shared conventions submodule. Never edit. |

## 2. Hardware verification

Code that talks to the sLAN_all gateway or the AiC-D controller is
verified only by a run on the real hardware with the operator present
(shared §5.1). A motor can move when commanded: confirm with the
operator that the axis is clear before any run that sends motion
commands.
