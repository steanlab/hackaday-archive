[← К проекту](../README.md)

# Solderless 5-Point Pogo-Pin SWD Fixture (STL)

Added a 3D-printable 5-point pogo-pin fixture (`pogo\_case.stl`, `pogo\_lid.stl`, and `pogo\_both` in the Files section) for unlocking and flashing stock EDG3-0590A boards without soldering SWD wires.

The 0.65 mm PCB slides into the body slots with the `2 BOT` test points facing up, while five P75 pins (`P1=VCC`, `P2=GND`, `P3=RST`, `P4=CLK`, `P5=DIO`) press down from a keyed 6 mm lid. Bottom support screws (3x M3x16 nylon) align strictly with verified component-free zones on the `1 TOP` side, avoiding the EFR32FG22, crystals, and battery clips. The body prints flat with zero supports.

Quick note before using it: remove the CR2450 cells before applying 3.3 V on `P1` (`VCC`), or keep `P1` as sense-only (`VTref`) so you can still power-cycle the tag during DCI unlock.

![](../assets/503ef381_2137641798317918517.jpg)