# GitLab CI

Example job for validating SDD specs and storing JSON, Markdown and SARIF artifacts.

```yaml
sdd-governance:
  image: python:3.12
  stage: test
  before_script:
    - python -m pip install -e ".[dev]"
  script:
    - mkdir -p reports/sdd
    - sdd validate examples/payment-api.sdd.yaml --format json --output reports/sdd/payment-api.json --strict-exit-codes
    - sdd validate examples/payment-api.sdd.yaml --format markdown --output reports/sdd/payment-api.md --strict-exit-codes
    - sdd validate examples/payment-api.sdd.yaml --format sarif --output reports/sdd/payment-api.sarif --strict-exit-codes
  artifacts:
    when: always
    paths:
      - reports/sdd/
```

Exit codes:

- `0`: approved.
- `1`: blocked by gate.
- `2`: usage, parsing or invalid file error.
- `3`: approved with warnings when `--strict-exit-codes` is enabled.
