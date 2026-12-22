# Distributed from a GitHub repository, as is, with no catalog listing

The project is published in one public GitHub repository and installed from it. The integration is installed through HACS from the repository's address (the Marketplace's "Add from a GitHub link" or a HACS custom repository), pinned to a release tag that equals the integration's `manifest.json` `version`. The firmware is installed through a short ESPHome stub (`firmware/example/`) that pulls `firmware/esp_touch_panel.yaml` and `firmware/components/` from the same tag. The author does not maintain it: the Issues tab is enabled (HACS expects one) but only collaborators can open issues, and there are none, it is not archived, and it is offered as it was when published, for anyone to fork.

## Considered Options

- **Submit to the HACS default catalog (the Home Assistant Marketplace)**: more reach, but a reviewed pull request and an expectation of upkeep. The audience is tiny (owners of one board) and the author has no time to maintain it.
- **Prebuilt firmware binaries with a web flasher**: easiest for users, but it needs a release pipeline, Wi-Fi provisioning and a binary per release, and no one will maintain them. The audience already builds ESPHome configs.
- **Copy the files by hand (how it was installed before)**: no packaging work, but the firmware and integration drift apart and each user copies six component folders.
- **Archive the repository**: states "as is" clearly, but HACS refuses archived repositories, so users could no longer install it.

## Consequences

- One tag per tested pair, starting at `1.0.0`, with the integration and firmware both at 1.0.0 at the tag (`docs/versioning.md`, "Releasing"). The stubs pin the same tag, so a user's firmware matches their integration.
- `firmware/esp_touch_panel.yaml` is a package: its local `external_components` entry moved into the stub, which loads the components from the repository by git. Working on the firmware means a local variant of the stub (`docs/flashing.md`).
- The custom sentences live inside the integration folder (HACS delivers only that folder) and the integration copies them into `/config/custom_sentences/en/`. A marker on the first line says which copies are the integration's to refresh and remove.
- The README says plainly that most of the project was written with Claude, that it is unsupported and that forking is the way to change it. The manifest's `issue_tracker` still names the repository because the field is required, and Issues are enabled, for collaborators only, for HACS's own validation; the README says nothing is answered.
- The Actions for HACS and hassfest validation stay in the repository so a fork can see what a valid layout looks like.
