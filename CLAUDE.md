## Agent skills

### Issue tracker

Issues and specs live as local markdown files under `.scratch/`. See `docs/agents/issue-tracker.md`.

### Triage labels

Default five-role vocabulary (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`). See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: one `GLOSSARY.md` and `docs/adr/` at the repo root. See `docs/agents/domain.md`.

## Versioning

Any change to the integration (`custom_components/`) or the firmware (`firmware/`) bumps that part's version in the same commit, and raises the matching floor in `tests/test_versions.py`. Rules and locations: `docs/versioning.md`.
