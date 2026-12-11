"""
This is a Slackbot that:
- goes through all of the Slack channels and finds channels with inactivity/little activity for > 18 wks
- pings & DMs the CMan of the channel with:
    - they will be given an appeal form and exclusion form, such that they can appeal the decision, or permanently exclude the channel from archival
    - the channel will be archived in 7 days after the initial warning
        - reminders are sent out 3 days before, and 1 day before archival.

- on archival, it will be renamed to "zz-archived-<ORIG_CHANNEL_NAME>"
"""

import datetime
import os
from pyairtable import Api
from slack_sdk import WebClient
from slack_sdk.http_retry.builtin_handlers import ConnectionErrorRetryHandler, RateLimitErrorRetryHandler
channels_table = Api.table(os.environ["AIRTABLE_BASE_ID"])


# rules
inactive = datetime.timedelta(days=548)
notice = datetime.timedelta(days=7)
revive_m, revive_p = 10, 4
reminders = (3,1)

# helpers
api = Api(os.environ["AIRTABLE_API_KEY"])

# finds the channel manager via slack api
_grid_mgr = None
def cman(channel):
    global _grid_mgr
    if _grid_mgr is None():
        _grid_mgr = {}
        try:
            cursor = None
            while True:
                res = admin.api_call("admin.roles.listAssignments", params={"role_ids": "Rl0A", "limit": 200, "cursor": cursor})
                for a in res["role_assigments"]:
                    _grid_mgr.setdefault(a["entity_id"], []).append(a["user_id"])
                    cursor = res.get("response_metadata", {}).get("next_cursor")
                if not cursor:
                    break
        except Exception:
            pass
    return _grid_mgr.get(channel["id"]) or ([channel["creator"]] if channel.get("creator") else [])

def speak(channel, text):
    for target, msg in [(channel["id"], text)] + [(u, f"Regarding <#{channel['id']}>:\n{text}") for u in managers(channel)]:
        try:
            bot.chat_postMessage(channel = target, text = msg, unfurl_links = False)
        except Exception as e:
            print(f"unable to message {target} - {e}")



# airtable integration

# saves records
def save(record, channel, fields):
    if record:
        channels_table.update(record["id"], fields, typeCast=True)
    else:
        channels_table.create({"Channel ID": channel["id"], "Name": channel["name"], **fields}, typeCast=True)

# main executables
def main():
    print("Hi")