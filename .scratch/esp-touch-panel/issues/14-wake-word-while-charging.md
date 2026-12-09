# 14: Wake word while charging

**What to build:** The wake word is listened for only while the Panel is charging. The owner picks the wake word from the stock open wake word models in Home Assistant, defaulting to "okay nabu". On battery the Panel shows the mic-off icon and voice starts by touch or key. This ticket is the memory check with everything running together: screen, Wi-Fi, Bluetooth beacon, voice and wake word.

**Blocked by:** 05 (Battery indicator), 12 (Room detection and Dashboard switching), 13 (Voice on demand with the Listening screen)

**Status:** done

- [x] While charging, saying the wake word starts the Listening screen
- [x] On battery, the wake word is off and the mic-off icon shows; touch or key still starts voice
- [x] Plugging in and unplugging switches the behaviour without a reboot
- [x] The owner can choose among the stock models from a dropdown in Home Assistant, and "okay nabu" is the default
- [x] The Panel runs for at least 30 minutes with everything enabled without a restart, and memory is recorded
- [x] Verified on the device and a log is returned

## Comments

Done, verified on the device by the owner (firmware 0.19.2; fixes on the way: 0.19.1 key during the error icon, 0.19.2 music ducked by 30 dB). Only four stock models exist in the `v2` repository (okay_nabu, hey_jarvis, hey_mycroft, alexa), all in the dropdown. The Status bar mic is a grey mic-off on battery and red only when muted. Known limit: the wake word is unreliable over loud music (speaker beside the microphones, no echo cancellation); a tap or the key works. Memory figures: `docs/hardware.md`.
