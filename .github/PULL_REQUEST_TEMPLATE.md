## Summary

<!-- Describe what this PR changes and why. Reference any related issue. -->

## Type of Change

- [ ] Bug fix (`advise`, `typography`, `spatial`, `imaging`, `craft`, `critic`, `diagnose`, `export`, `preflight`, installer, CLI)
- [ ] New or updated journal profile (backed by official publisher URL)
- [ ] Showcase figure or craft playbook improvement
- [ ] Documentation, tests, or release maintenance

## Verification Checklist

- [ ] `pytest -q` passes 100% locally (`0` failures)
- [ ] Affected `showcase/*/report.txt` logs report `0 FAIL` and `0 WARN`, and `figurista score` returns `ship` (`>= 9.0/10`, `0` defects)
- [ ] Zero `bbox_inches="tight"` calls and zero generative AI chart pixels
- [ ] Any new/edited journal profile includes verified publisher URLs and `tests/test_profiles.py` coverage
- [ ] Checked diff for accidental secrets, `.env` files, PII, or personal machine paths (`C:\Users\...`, `/Users/...`)
