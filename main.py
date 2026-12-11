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

# code copied from earlier commit
# _mgr = None
# def cman(channel):
#     global _mgr
#     if _mgr is None():
#         _mgr = {}
#         try:
#             cursor = None
#             while True:
#                 res = admin.api_call("admin.roles.listAssignments", params={"role_ids": "Rl0A", "limit": 200, "cursor": cursor})
#                 for a in res["role_assigments"]:
#                     _mgr.setdefault(a["entity_id"], []).append(a["user_id"])
#                     cursor = res.get("response_metadata", {}).get("next_cursor")
#                 if not cursor:
#                     break
#         except Exception:
#             pass
#     return _mgr.get(channel["id"]) or ([channel["creator"]] if channel.get("creator") else [])

def _load_mgrs():
    mgrs = {}
    cursor = None
    while True:
        res = admin.api_call(
            "admin.roles.listAssignments", 
            params={"role_ids": "Rl0A",
                    "limit": 20,
                    "cursor": cursor})
        for a in res.get("role_assignments", []):
            mgrs.setdefault(a['entity_id'], []).append(a['user_id'])
        cursor = res.get("response_metadata", {}).get("next_cursor")
        if not cursor:
            break
    return mgrs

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
    channels = slack.conversations_list(types="public_channel", exclude_archived=True, limit=1000)["channels"]
    print(f"{len(channels)} channels")

    for c in channels:
        chid, name = c["id"], c["name"]
        if chid in exempt or name in exempt:
            if state.pop(chid, None):
                print(f"#{name} is exempt. Skipping")
            continue
        last = latest(c)
        warned = state.get[chid]
        if warned:
            if last > warned["at"]:
                print(f"#{name} is now active")
                del state[id]
            elif now >= warned["deadline"]:
                print(f"#{name} is being archived")
                slack.chat_postMessage(channel=chid, text=":bin_your_rubbish: This channel is being archived due to inactivity.")
                slack.conversations_join(channel=chid)
                slack.conversations_rename(channel=chid, name=f"zz-cbin-archive-{name}"[:80])
                slack.conversations_archive(channel=chid)
                del state[chid]
        elif now - last > INACTIVE:
            print(f"#{name} is being warned for inactivity")
