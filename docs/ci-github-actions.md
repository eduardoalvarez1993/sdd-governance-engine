# GitHub Actions

Example workflow for validating SDD specs and uploading SARIF.

```yaml
name: SDD Governance

on:
  pull_request:
  push:
    branches:
      - main

jobs:
  validate-sdd:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      security-events: write
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Install engine
        run: python -m pip install -e ".[dev]"

      - name: Validate SDD specs as SARIF
        run: |
          mkdir -p reports/sdd
          sdd validate examples/payment-api.sdd.yaml --format sarif --output reports/sdd/payment-api.sarif --strict-exit-codes

      - name: Upload SARIF
        uses: github/codeql-action/upload-sarif@v3
        if: always()
        with:
          sarif_file: reports/sdd/payment-api.sarif
```

Exit codes:

- `0`: approved.
- `1`: blocked by gate.
- `2`: usage, parsing or invalid file error.
- `3`: approved with warnings when `--strict-exit-codes` is enabled.
