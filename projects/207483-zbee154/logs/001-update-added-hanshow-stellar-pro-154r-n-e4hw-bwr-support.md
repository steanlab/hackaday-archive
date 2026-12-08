[← К проекту](../README.md)

# Update: Added Hanshow Stellar Pro-154R-N-E4HW (BWR) support

ZBee154 now supports the Hanshow Stellar Pro-154R-N-E4HW (1.54 inch, 200x200, black, white, red) alongside the Hanshow Nebular 154 BWRY lineup (Nebular-154R-N, Nebular-Plus-154Q-N, and Nebular-Pro-154Q-N).

![](../assets/0ec59ab9_6766901796747893257.jpg)

Firmware binaries are now split by hardware model: use ZBee154-Nebular154 (IMAGE\_TYPE 0x8154) for Nebular BWRY tags and ZBee154-StellarPro154R (IMAGE\_TYPE 0x8155) for Stellar Pro-154R-N BWR tags. Make sure to flash the .bin matching your specific tag, as the two boards use different display pinouts and controllers.

On BWR panels, yellow accents automatically fall back to red, while the existing Zigbee2MQTT converter, ZHA quirk, and Home Assistant Blueprints work out of the box with no changes needed.

p.s. The contact layout for the first 1-wire flash is different on this model compared to the Nebular ones. The pads are right under the battery, so you don't need to open up the case.

![](../assets/b469f6bb_1284021796748063002.jpg)