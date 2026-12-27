"""One-shot approval for TV Timer v1.16. Never persist or log the PIN."""
import http.client
import json
import time


def request(action=None, pin=None):
    conn = http.client.HTTPConnection("127.0.0.1", 8765, timeout=2)
    try:
        if action:
            data = dict(action=action, pin=pin)
            if action == "add":
                data["minutes"] = 5
            conn.request("POST", "/api/do", json.dumps(data),
                         {"Content-Type": "application/json"})
        else:
            conn.request("GET", "/api/state")
        response = conn.getresponse()
        if response.status != 200:
            raise IOError("timer unavailable")
        data = json.loads(response.read(262144))
        if not action:
            return data
        if data.get("ok") is not True:
            raise ValueError("command rejected")
        return data["state"]
    finally:
        conn.close()


def lock_clear(state, horizon=0):
    schedule = state.get("lockAt")
    return schedule is None or (isinstance(schedule, dict)
            and isinstance(schedule.get("at"), (int, float))
            and schedule["at"] > (time.time() + horizon) * 1000)


def active(state):
    return (state.get("status") == "watching" and state.get("who")
            and not state.get("nightUntil") and lock_clear(state)
            and isinstance(state.get("remainingMinutes"), int)
            and state["remainingMinutes"] > 0)


class Episode:
    def __init__(self, pin, api=request):
        self.api = api
        self.pin = None
        self.extended = False
        state = api()
        if not active(state):
            raise ValueError("need a timed session before scheduled lock")
        self.who = state["who"]
        self.minutes = state["remainingMinutes"]
        if not self.matches(api("check", pin)):
            raise ValueError("session changed")
        self.pin = pin

    def matches(self, state):
        return (active(state) and state["who"] == self.who
                and state["remainingMinutes"] <= self.minutes)

    def tick(self, still_current):
        if self.pin is None:
            return False
        state = self.api()
        if not self.matches(state):
            self.pin = None
            return False
        self.minutes = state["remainingMinutes"]
        if self.minutes <= 1 and still_current():
            if not lock_clear(state, 365):
                return False
            # The original timer can only extend in increments of >= 5 min.
            # Never retry a write if its outcome is unknown.
            self.extended = True
            result = self.api("add", self.pin)
            self.minutes += 5
            if not self.matches(result) or result["remainingMinutes"] <= 1:
                raise IOError("extension not confirmed")
        return True

    def finish(self, ended, safe=lambda: True):
        pin, self.pin = self.pin, None
        if pin is None or not (ended or self.extended):
            return False
        if not self.matches(self.api()) or not safe():
            return False
        return self.api("stop", pin).get("status") == "locked"
