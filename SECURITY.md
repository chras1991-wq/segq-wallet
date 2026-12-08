# Security policy

This project and its upstream PQSB implementation are unaudited research software.
Mainnet transaction creation and broadcast are not implemented. A successful
signature, build or model test is not an independent security audit.

Do not post vault JSON files, private keys, recovery material or personal data in
issues. Report ordinary reproducible bugs with synthetic, unfunded test data only.
For a suspected vulnerability involving secret data, first ask the maintainer to
establish a private reporting channel; do not disclose details publicly.

Current validation includes address checksums, parameter validation, source
integrity checks, backup recovery and tamper tests. Upstream pinned-lock witness
tests have passed against the script model. Full Bitcoin Core consensus/regtest
validation and an independent audit remain outstanding.

Signing/release approvers must use MFA. Source changes affecting the engine,
build scripts, dependency source or release configuration require review before
any signing request. No secrets are needed for pull-request test workflows.
