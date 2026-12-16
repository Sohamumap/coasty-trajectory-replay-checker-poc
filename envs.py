"""A tiny mock desktop app: a to-do list with a form."""
import itertools, random


class TodoApp:
    def __init__(self, seed=None, leak_random=False):
        self.items, self.form, self.leak = [], "", leak_random
        self.rng = random.Random(seed)
        self.clock = itertools.count(1000)

    def step(self, action):
        kind, _, arg = action.partition(":")
        if kind == "type":
            self.form += arg
        elif kind == "submit" and self.form:
            iid = self.rng.randint(1, 10**6) if self.leak else len(self.items) + 1
            self.items.append({"id": iid, "text": self.form, "done": False})
            self.form = ""
        elif kind == "check":
            for it in self.items:
                if it["text"] == arg:
                    it["done"] = True
        return {"items": [dict(i) for i in self.items], "form": self.form, "timestamp": next(self.clock)}
