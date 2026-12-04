[← К проекту](README.md)

# pin16 — Build Instructions

[Close](javascript:void(0); "Close")

# [pin16](https://hackaday.io/project/207441-pin16)

Custom Bluetooth firmware for Solum EL016Fxxxx/EL022Fxxxx e-paper tags: PWA, NFC control, optional OpenDisplay mode, BTHome beacon

[![siarhei-besarab](https://cdn.hackaday.io/images/resize/24x24/9917201794737289560.jpg)Siarhei Besarab](https://hackaday.io/steanlab)

* 1

  Get a supported tag

  pin16 targets Solum ESL tags built on the Silicon Labs EFR32BG22C224F512IM40 with 512 KB external SPI flash, an NFC chip, and a CR2450 coin cell. Panels supported: EL016F5W4C, EL016F6W4A (200x200) and EL022F5C4C (296x160, scanned as 160x296). Other tags on the same board report themselves over Bluetooth but aren't usable until their panel driver is added.
* 2

  Check the lock state

  Factory tags ship with a locked EFR32BG22. Unlocking it over SWD erases the factory firmware for good, with no way to back it up, and leaves the tag with no bootloader afterward. There's no undo here, so treat this step as one-way before starting.
* 3

  Wire up SWD

  [Connect](https://raw.githubusercontent.com/steanlab/pin16/refs/heads/main/docs/USER_GUIDE.md) an SWD programmer to the tag. Pin mapping for the panel, NFC, and debug lines is in `docs/` in the repo.
* 4

  First flash (factory tag)

  Flash the all-in-one image `SOLUM_BTL_FULL_vN.s37` (bootloader plus firmware) over SWD. Full step-by-step is in `docs/USER_GUIDE.md`, under "First install on a factory tag."
* 5

  Open the control page

  The page lives in `docs/` (`index.html` plus service worker and manifest) and talks to the tag over Web Bluetooth, no app needed. It works in English and Russian and installs offline as a PWA.
* 6

  Pair and load content

  Tap the tag's NFC to open its connection window (open for 60 seconds after the tap for anything sensitive), connect from the page, and upload images, set up the slideshow, or configure the BTHome beacon.
* 7

  Later updates

  Once the tag runs pin16 with a bootloader, update it over Bluetooth from the page's "Firmware update" card using `pin16_vN.ota.bin`. No SWD needed again, unless you're recovering a tag that has a bootloader but needs a fresh `firmware.s37` flashed at address 0x6000.

# Become a Hackaday.io Member

Create an account to leave a comment.
Already have an account?
[Log In](https://hackaday.io/signin).

[Sign up with Github](https://hackaday.io/auth/github)
[Sign up with X](https://hackaday.io/auth/twitter)
OR

[About Us](https://hackaday.com/about/)
[Contact Hackaday.io](mailto:projects-contact@hackaday.com)
[Give Feedback](https://hackaday.io/project/37)
[Terms of Use](https://hackaday.io/tos)
[Privacy Policy](https://supplyframe.com/company/privacy)
[Hackaday API](https://dev.hackaday.io/)
[Do not sell or share my personal information](#)

[© 2026 Hackaday](https://hackaday.io/)

![](//analytics.supplyframe.com/trackingservlet/impression?action=pageImpression&zone=HIO_instructions&extra=logged%3Dfalse%7ChaveAccountCookie%3D0%7C&ab=undefined)