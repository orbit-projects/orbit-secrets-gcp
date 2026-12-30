# Development

Use injectable fake client/credential factories. Tests must prove exact provider request arguments, version extraction, bounded response handling, error sanitization, cancellation, concurrent-close draining, and idempotent shutdown without provider credentials. Keep provider SDK imports lazy so contract tests can execute without cloud configuration.

```bash
python -m pip install -e '.[dev]'
pytest
ruff check src tests
ruff format --check src tests
mypy
python -m build
```

Declare the SDK dependency range tested in CI. Fake clients establish adapter logic only; they do not establish cloud service compatibility or IAM policy correctness.

## Release readiness

CI installs the built wheel and source distribution into separate temporary targets without
resolving dependencies, then verifies imports come from each installed archive. This checks
archive contents, but not installation against independently published dependency releases.

Before publishing a release, verify the exact source revision, dependency set, and built artifacts:

- Require the hosted Python 3.11–3.14 matrix, dependency audit, and wheel/source builds to pass on
  the candidate commit. Inspect distribution contents and runtime dependencies; editable installs
  alone do not validate packaging.
- Check the supported `google-cloud-secret-manager` and `google-auth` versions against the async
  access and client lifecycle APIs used by this adapter. Keep SDK compatibility evidence aligned
  with package dependency bounds.
- Preserve fake-backed coverage for resource-name validation, latest and explicit positive version
  access, byte payload and version extraction, sanitized provider failures, timeout/concurrency
  bounds, cancellation, active-call draining, and repeated shutdown. These checks do not establish
  Secret Manager service behavior or IAM policy.
- Verify Application Default Credentials and workload identity guidance, narrowly scoped secret
  version access, project/resource configuration, finite requests, and shutdown ownership. Keep
  secret payloads and raw provider responses out of logs, test artifacts, and release notes.
- Confirm changelog, supported Python range, package metadata, and alpha status agree with the
  release candidate. Distinguish fake-backed CI from live GCP evidence.

Optional live validation must use a dedicated non-production project and one synthetic secret
version with read-only access. Never use production secrets or record secret payloads in CI output.

## Live Google Cloud check

The opt-in live test calls Secret Manager through the real async GAPIC client and Application
Default Credentials. Set `ORBIT_SECRETS_RUN_LIVE_TESTS=1` and
`ORBIT_GCP_SECRETS_TEST_SECRET_NAME` to a dedicated synthetic secret resource in a non-production
project. Optionally set `ORBIT_GCP_SECRETS_TEST_VERSION` to pin a positive version number. Grant the
workload identity read access only to the required secret/version. The check reads twice and asserts
version metadata; it never prints or asserts secret contents.
