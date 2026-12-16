from replay import record, replay, state_hash, outcome
from envs import TodoApp
A = ["type:a", "submit", "type:b", "submit"]

def test_volatile_keys_ignored():
    assert state_hash({"x": 1, "timestamp": 5}) == state_hash({"x": 1, "timestamp": 9})

def test_seeded_env_replays():
    assert replay(lambda: TodoApp(seed=3), record(lambda: TodoApp(seed=3), A))["deterministic"]

def test_leaky_env_diverges_at_first_submit():
    import random; random.seed()
    r = replay(lambda: TodoApp(leak_random=True), record(lambda: TodoApp(leak_random=True), A))
    assert not r["deterministic"] and r["diverged_at"] == 1

def test_outcome():
    assert outcome({"n": 2}, {"two": lambda s: s["n"] == 2})["success"]
    assert outcome({"n": 1}, {"two": lambda s: s["n"] == 2})["failed_checks"] == ["two"]
