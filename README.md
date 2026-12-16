# Trajectory replay checker for computer-use environments

**An independent proof of concept for Coasty, built by Soham Umap ([Narrator Systems](https://narrator.systems)).**

> I am not affiliated with Coasty. I read your public site and launch post, worked out a problem I think you are likely to face as you grow, and built a small working answer to it. Everything here runs on made-up sample data. Nothing comes from your systems.

## What I understand you do

Coasty builds environments and data for training and evaluating computer-use agents, the kind of agents that click and type through real desktop and web apps.

## The problem I think you face

Training and evaluation on recorded trajectories only work if the environment is deterministic. One unseeded random id, a clock in the page, or an animation that finishes at a different time makes the same actions lead to a different screen, so a recorded trajectory silently stops matching and the reward signal becomes noise. These bugs are hard to spot by eye because the screens look almost the same.

## What this proof of concept does

- Hashes the environment state after every action, ignoring fields that are expected to change, such as timestamps and request ids.
- Replays a recorded trajectory in a fresh environment and reports the first step where the state no longer matches, with the action that caused it.
- Grades by outcome (is the task actually done?) as well as by path, so a different but valid route still passes.
- Ships a tiny mock to-do app with a planted unseeded random id, to show the checker finding it at the exact step.

## How it works

```mermaid
flowchart TD
    A[Record: run actions in env] --> B[Hash state after each step, minus volatile fields]
    B --> C[(Trajectory: action + hash per step)]
    C --> D[Replay in a fresh env]
    D --> E{Hash matches at step i?}
    E -->|yes, all steps| F[Deterministic: safe for training and eval]
    E -->|no| G[Report first divergent step and action]
    G --> H[Fix the env: seed RNG, freeze clock, wait for animation]
    F --> I[Outcome checks on final state]
    I --> J[Success or failed checks]
```

## Architecture

```mermaid
flowchart LR
    ENV[Environment factory] --> REC[replay.record]
    REC --> TR[(Trajectory store)]
    TR --> REP[replay.replay]
    ENV --> REP
    REP --> RPT[Divergence report]
    ENV --> OUT[replay.outcome]
    OUT --> GR[Grade]
```

## Run it

Needs Python 3.10 or newer. No other packages are needed except `pytest` for the tests.

```bash
python3 demo.py          # runs the end-to-end demo on the sample data
python3 -m pytest -q     # runs the tests (4 passed)
```

## Demo output

```text
Seeded env, replay: {'deterministic': True, 'diverged_at': None}
Unseeded env, replay: {'deterministic': False, 'diverged_at': 1, 'action': 'submit'}
Outcome: {'success': False, 'failed_checks': ['call mum done']}
```

## What's in the repo

| File | What it does |
|---|---|
| `replay.py` | State hashing, record, replay and outcome grading |
| `envs.py` | A made-up to-do app, with an option that leaks unseeded randomness |
| `demo.py` | Shows the seeded env replaying cleanly and the leaky one diverging |
| `tests/` | Tests for hashing, replay, divergence and outcome checks |

## What I inferred, and the limits

I inferred this from Coasty's public focus on computer-use environments and data. I don't know how you capture state (DOM, accessibility tree or screenshots), so the state here is a plain dict; with screenshots the hash would become a perceptual hash with a tolerance.

This is a starting point, sized to show the approach in an afternoon's read, not a finished product. In a real engagement I would build it against your actual stack, data and edge cases.

## Work with me

I'm Soham Umap, founder of [Narrator Systems](https://narrator.systems). I build practical AI agents and automation, and I'd be glad to take this further with your team, whether that means hardening this idea, building something adjacent, or a written review of where your product could improve.

- Website: [narrator.systems](https://narrator.systems)
- GitHub: [@Sohamumap](https://github.com/Sohamumap)
