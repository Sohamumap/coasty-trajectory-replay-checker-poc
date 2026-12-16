from replay import record, replay, outcome
from envs import TodoApp
actions = ["type:buy milk", "submit", "type:call mum", "submit", "check:buy milk"]
good = lambda: TodoApp(seed=1)
leaky = lambda: TodoApp(leak_random=True)  # ids come from an unseeded RNG
traj = record(good, actions)
print("Seeded env, replay:", replay(good, traj))
traj2 = record(leaky, actions)
print("Unseeded env, replay:", replay(leaky, traj2))
env = TodoApp(seed=1)
for a in actions:
    s = env.step(a)
print("Outcome:", outcome(s, {"milk done": lambda s: any(i["text"] == "buy milk" and i["done"] for i in s["items"]),
                             "two items": lambda s: len(s["items"]) == 2,
                             "call mum done": lambda s: any(i["text"] == "call mum" and i["done"] for i in s["items"])}))
