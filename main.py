# deadline rushing version

import json, os, sys, time, tomllib
from slack_sdk import WebClient

exempt = [
    "",
]

DAY = 86400
slack = WebClient(os.environ["SLACK_TOKEN"])
self = slack.auth_test()["user_id"]
INACTIVE = float(os.environ.get("INACTIVE_DAYS", "548")) * DAY
NOTICE = float(os.environ.get("NOTICE_DAYS", "7")) * DAY
STATE = "state.json"

def latest(channel):
    for m in slack.conversations_history(channel=channel["id"], limit=50)["messages"]:
        if m.get("user") != self and m.get("subtype") in (None, "bot_message", "file_share", "thread_broadcast"):
            return max(float(m["ts"]), float(m.get("latest_reply", 0)))
    return channel["created"]

def xmp():
    print("Hi")
    
def exec():
    now = time.time()
    state = json.load(open(STATE)) if os.path.exists(STATE) else {}
    exempt = xmp()