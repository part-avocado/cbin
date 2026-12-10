"""
This is a Slackbot that:
- goes through all of the Slack channels and finds channels with inactivity/little activity for > 18 wks
- pings & DMs the CMan of the channel with:
    - they will be given an appeal form and exclusion form, such that they can appeal the decision, or permanently exclude the channel from archival
    - the channel will be archived in 7 days after the initial warning
        - reminders should be sent out 3 days before, and 1 day before deletion.

"""

import datetime
import os

# rules
inactive = datetime.timedelta(days=548)
notice = datetime.timedelta(days=7)
revive_m, revive_p = 10, 4
reminders = (3,1)