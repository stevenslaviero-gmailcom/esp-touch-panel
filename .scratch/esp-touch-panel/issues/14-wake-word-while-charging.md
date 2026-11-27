# 14: Wake word while charging

**What to build:** The wake word is listened for only while the Panel is charging. The owner picks the wake word from the stock open wake word models in Home Assistant, defaulting to "okay nabu". On battery the Panel shows the mic-off icon and voice starts by touch or key. This ticket is the memory check with everything running together: screen, Wi-Fi, Bluetooth beacon, voice and wake word.

**Blocked by:** 05 (Battery indicator), 12 (Room detection and Dashboard switching), 13 (Voice on demand with the Listening screen)

**Status:** ready-for-agent

- [ ] While charging, saying the wake word starts the Listening screen
- [ ] On battery, the wake word is off and the mic-off icon shows; touch or key still starts voice
- [ ] Plugging in and unplugging switches the behaviour without a reboot
- [ ] The owner can choose among the stock models from a dropdown in Home Assistant, and "okay nabu" is the default
- [ ] The Panel runs for at least 30 minutes with everything enabled without a restart, and memory is recorded
- [ ] Verified on the device and a log is returned
