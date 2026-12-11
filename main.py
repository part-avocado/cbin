# deadline rushing version

import json, os, sys, time, tomllib
from dotenv import load_dotenv
from slack_sdk import WebClient

load_dotenv()

exempt = [
    "",
]

DAY = 86400
slack = WebClient(os.getenv("SLACK_TOKEN"))
self = slack.auth_test()["user_id"]
INACTIVE = 548 * DAY
NOTICE = 14 * DAY
STATE = "state.json"

def latest(channel):
    for m in slack.conversations_history(channel=channel["id"], limit=50)["messages"]:
        if m.get("user") != self and m.get("subtype") in (None, "bot_message", "file_share", "thread_broadcast"):
            return max(float(m["ts"]), float(m.get("latest_reply", 0)))
    return channel["created"]

def xmp():
    names = list(exempt)
    try:
        with open(os.getenv("CONFIG_FILE", "config.toml"), "rb") as f:
            names += tomllib.load(f).get(exempt, [])
    except FileNotFoundError:
        pass
    return {x.strip().lstrip("#").lower() for x in names}


def exec():
    now = time.time()
    state = json.load(open(STATE)) if os.path.exists(STATE) else {}
    exempt = xmp()