[← К проекту](../README.md)

# Solderless Flashing: 3D-Printed Pogo-Pin Jig for Hanshow 2.13" ESLs

To make flashing multiple Hanshow Stellar Pro-213R-N and Stellar-M3N@ tags easier without soldering fine wires to every PCB, I put together a two-part 3D-printed pogo-pin programming fixture, available as zbee213\_pogo\_jig\_stl.zip in the project Files. To see how the individual parts look and rotate them in interactive 3D before downloading, check the [Custom parts and enclosures section on the companion Hackster.io project page](https://www.hackster.io/steanlab/zbee213-zigbee-3-0-firmware-for-2-13-e-ink-esls-54de19).

The tray holds the bare housing PCB-side up after removing the dual CR2450 battery cradle, keyed by a corner chamfer near the antenna end (crossed-out Pb and + markings) so the tag cannot be rotated 180 degrees. A snap-over cap carries five P75-E2 spring-loaded pogo pins and a stepped pocket for a Waveshare RP2040-Zero.

![](../assets/ba067037_6168861797272234254.jpg)

Because P75-E2 pins have a 1.30 mm conical tip and a 1.02 mm barrel while the printed bores are 1.15 mm, the pins are inserted bottom-up (tail first from the boss side), set to 2.5 mm protrusion below the boss, and secured on top with a tiny drop of epoxy.

![](../assets/fe9fd82e_6456091797272121134.png)

Wiring inside the cap matches the bidirectional SWire setup required by hanshow-rp2040-programmer v1.6: SWS goes to GP0 through a 1 kOhm series resistor plus directly to GP1 on the pogo-pin side, RST goes to GP2, GND to GND, VCC strictly to 3V3, and optional TX logging to GP5. Two standard rubber bands across the end grooves hold the cap down against the spring preload.

The video below shows a layer-by-layer 3D print simulation of the assembled fixture (sliced with [Kiri:Moto](https://grid.space/kiri/) using gyroid infill on a Bambu Lab A1 profile, rendered via [Obloid](https://obloid.app/tools/print-timelapse)). Remember to print the separate tray and cap STLs in PETG (0.16 mm layers, no supports) and start with the included tray\_test and calib verification prints to confirm pad alignment with a marker before assembling the final cap.

[🎬 Watch video on Vimeo (https://vimeo.com/1255181003)](https://vimeo.com/1255181003)