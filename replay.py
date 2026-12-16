"""Replay checker for computer-use agent environments.

A recorded trajectory is a list of (action, state hash after the action). Replaying the
actions in a fresh copy of the environment must reproduce the same hashes; the first step
where it does not is where the environment is non-deterministic (a clock, a random id,
an unseeded animation) and the trajectory can no longer be trusted for training or eval.
"""
import hashlib, json

VOLATILE_KEYS = {"timestamp", "request_id", "cursor_blink"}


def state_hash(state, ignore=VOLATILE_KEYS):
    def clean(x):
        if isinstance(x, dict):
            return {k: clean(v) for k, v in sorted(x.items()) if k not in ignore}
        if isinstance(x, list):
            return [clean(v) for v in x]
        return x
    return hashlib.sha256(json.dumps(clean(state), sort_keys=True).encode()).hexdigest()[:16]


def record(env_factory, actions, ignore=VOLATILE_KEYS):
    env = env_factory()
    return [{"action": a, "hash": state_hash(env.step(a), ignore)} for a in actions]


def replay(env_factory, trajectory, ignore=VOLATILE_KEYS):
    env = env_factory()
    for i, step in enumerate(trajectory):
        h = state_hash(env.step(step["action"]), ignore)
        if h != step["hash"]:
            return {"deterministic": False, "diverged_at": i, "action": step["action"]}
    return {"deterministic": True, "diverged_at": None}


def outcome(state, checks):
    """Outcome-based grading: did the task get done, regardless of the path?"""
    failed = [name for name, fn in checks.items() if not fn(state)]
    return {"success": not failed, "failed_checks": failed}
