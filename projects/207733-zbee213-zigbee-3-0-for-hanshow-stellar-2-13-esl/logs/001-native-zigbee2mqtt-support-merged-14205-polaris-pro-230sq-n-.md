[← К проекту](../README.md)

# Native Zigbee2MQTT Support Merged (#14205) + Polaris Pro 230SQ-N (4-Color BWRY)

![](../assets/9311ab99_8778911797948482358.png)

Big milestone for the ZBee lineup: following our unified upstream proposal, Zigbee2MQTT creator Koenkk merged PR #14205 into zigbee-herdsman-converters (released in 26.145.0), bringing native plug-and-play support for ZBee154, ZBee213, and ZBee437. If you run Zigbee2MQTT edge/dev, it works out of the box today, and standard Home Assistant add-on users will get it automatically in the next regular Z2M release without needing enable\_external\_js or manual .mjs files.

On the hardware side, ZBee213 also added full support for the 2.30-inch Hanshow Polaris Pro 230SQ-N (250x122 4-color BWRY using the Fitipower JD79667 controller), giving you native black, white, yellow, and red rendering right alongside the 2.13-inch Stellar Pro-213R-N, M3N@, MN@, and 212x104 MFN@ freezer boards.

For anyone wanting larger wall dashboards, I also released ZBee350 (3.50" 480x232 BWRY) and ZBee420 (4.20" 400x300 BWR) with follow-up Z2M PR #14238 already open:

ZBee350: <https://github.com/steanlab/ZBee350>  
ZBee420: <https://github.com/steanlab/ZBee420>  
ZBee437: <https://github.com/steanlab/ZBee437>  
PR #14205: <https://github.com/Koenkk/zigbee-herdsman-converters/pull/14205>