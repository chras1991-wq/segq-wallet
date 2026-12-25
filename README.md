<!-- BONSAI-CURRENT -->
# Bonsai

The current website is an independent Bitcoin token and post-quantum research
project at https://segq.vercel.app/. The planned token supply is 21 million;
no token is issued and no Bitcoin deposit or spending flow is active.

The current local profile tool integrates the pinned experimental Bonsai
reference implementation. It is not a spendable Bitcoin wallet and is not
associated with Valar Group or Zcash. See [current status](BONSAI-STATUS.md),
[reference adapter](bonsai-wasm/README.md) and [issuance draft](web/public/token-plan.json).
The previous collectible and ordinary-wallet flows are retired. The software
below is retained as legacy research source and does not describe a live service.

---

# SegQ Wallet

An experimental Windows desktop application for local PQSB vault creation and
restoration, public Bitcoin balances, and SegQ inscription tracking. The interface
uses a white background, restrained typography and six local interface languages.

**Research software. Mainnet spending is not implemented. Releases are currently
unsigned and not independently audited. Do not use this software to secure
substantial funds. No certified quantum-security compliance is claimed.**

## Features

- Create independent level-80 PQSB locks from operating-system randomness.
- Restore offline backups and reject modified scripts, wrong networks and used locks.
- Verify the bundled PQSB source against a pinned integrity manifest.
- Track checksummed Bitcoin mainnet P2WSH addresses, balances and transactions.
- Match SegQ issuance records with ord ownership and confirmed, unspent Bitcoin outputs.
- Read private backups locally; store only public addresses in wallet metadata.
- English, Simplified Chinese, Spanish, Japanese, Korean and Thai interfaces.
- Bundle Python and Tcl/Tk in a standard Windows MSIX; no separate Python or Git installation.

An address alone is not proof of PQSB protection. Asset ownership is
indexer-reported rather than independently validated by a Bitcoin full node.
Unissued editions and presale reservations are not counted as owned inscriptions.
The level-80 parameter is an upstream classical work bound, not a certification.

## Build and test

On Windows, with official Python 3.12 including Tcl/Tk:

```powershell
python -B -m unittest discover -s wallet -p "test_*.py" -v
python wallet/build_wallet.py
python wallet/bundle_windows.py
python wallet/verify_msix.py wallet-release/SegQWallet-0.2-x64.msix
```

The build uses the Windows .NET Framework compiler and the public Windows
Packaging API. The GitHub Actions workflow runs the tests and produces unsigned
release artifacts. Source builds require Python; the resulting MSIX includes it.
An unsigned MSIX cannot be treated as a trusted installer.

## Protocol provenance

The shipped engine is the MIT-licensed lock implementation from
[EspressoSystems/PQSB](https://github.com/EspressoSystems/PQSB) at revision
`944bc932151ea61bfd4774b6855a36a2b96b62bb`. Only the eight licensed modules needed
by local lock operations are included. Upstream's excluded scanner, RPC and
explorer source are not redistributed. See [third-party notices](THIRD_PARTY_NOTICES.md).

## Code signing policy

**Status: preparing a free-signing application; not approved, not signed.**
We intend to apply to SignPath Foundation. No sponsorship, approval or signing
availability is implied. If accepted, signed releases will carry the attribution:
��Free code signing provided by SignPath.io, certificate by SignPath Foundation��.

Repository owner `chras1991-wq` is the maintainer, reviewer and proposed signing
approver. A release requires maintainer review and manual signing approval.
Signing must originate from the repository's reviewed build workflow. Repository
and signing accounts must use multi-factor authentication before signing is enabled.
No signing key, API credential or certificate private key belongs in this repository.

Signing verifies provenance and integrity; it does not audit the PQSB protocol or
guarantee immediate Microsoft SmartScreen reputation. Package publisher identity
must match the certificate actually used; rebuild the manifest after approval.

## Privacy and security

See [privacy](PRIVACY.md) and [security](SECURITY.md). Network reads start only
after explicit session consent. Secret vault files must stay on encrypted offline
storage. Restore a second backup and compare the full address before any deposit.

## License

Original wallet code: [MIT](LICENSE). Third-party notices and licenses remain in effect.
The license does not grant rights to SegQ NFT artwork, third-party trademarks,
personal data or vault secrets. This repository contains no NFT artwork or backups.

