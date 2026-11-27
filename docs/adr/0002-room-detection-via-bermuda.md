# Room detection uses Bermuda: the Panel advertises, proxies listen

The Panel broadcasts an iBeacon and the Bermuda integration estimates its Room from ESPHome Bluetooth proxies placed in rooms (two to start). The alternative was the Panel scanning for fixed beacons, which costs battery on a mobile device and competes for memory and the radio with LVGL, voice and wake word, a combination ESPHome documents as crash-prone.

## Considered Options

- **Panel scans for fixed beacons**: no proxies needed and beacons run on coin cells, but the load lands on the Panel.
