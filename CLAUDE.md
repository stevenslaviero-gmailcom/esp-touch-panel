## Agent skills

### Issue tracker

Issues and specs live as local markdown files under `.scratch/`. See `docs/agents/issue-tracker.md`.

### Triage labels

Default five-role vocabulary (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`). See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: one `GLOSSARY.md` and `docs/adr/` at the repo root. See `docs/agents/domain.md`.

## Versioning

Any change to the integration (`custom_components/`) or the firmware (`firmware/`) bumps that part's version in the same commit, and raises the matching floor in `tests/test_versions.py`. Rules and locations: `docs/versioning.md`.

## On-device test checklists

Whenever a ticket needs checking on the device, add its checklist to `docs/testing.md` (a `## <Feature name> checklist` section named by the feature, not the ticket number, in the same commit as the change), stating which firmware and integration versions to install. Do not wait to be asked, and do it for every ticket that ends in "Verified on the device".
