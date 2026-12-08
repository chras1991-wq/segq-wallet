# Free-signing application draft

Status: preparation only; no application has been sent and no signing is approved.

- Project: SegQ Wallet
- Proposed repository: https://github.com/chras1991-wq/segq-wallet
- License: MIT for original wallet code; upstream licenses retained.
- Maintainer / proposed release approver: GitHub user chras1991-wq.
- Platform: Windows 10/11 x64 desktop application.
- Requested service: SignPath Foundation free open-source code signing.
- Intended signing targets: the project's own Windows launcher and installer package.
- Dependencies: official Python/Tcl/Tk runtime, Windows .NET Framework and eight
  MIT-licensed PQSB modules pinned to an upstream revision.
- Build origin: GitHub Actions, reviewed source, SHA-pinned build actions, no
  credentials required for test builds.
- Privacy: network requests start only after explicit user consent. No telemetry.
  Vault backups and secrets are never uploaded; providers receive public addresses.
- Function: experimental local PQSB vault creation/restoration and public BTC / SegQ
  inscription tracking. No mining, vulnerability scanning or remote exploitation.
- Limitations: mainnet spending is not implemented; neither the app nor the
  upstream protocol has an independent security audit.

Required before submission:

1. Create and populate the public repository under its actual owner.
2. Complete a clean, verifiable Windows CI build and publish an unsigned release
   with accurate documentation and privacy/security notices.
3. Verify maintainer MFA and assign signing approval roles.
4. Confirm the application form's current requirements and obtain any necessary
   contact details directly from the maintainer.
5. Submit only accurate project/reputation information. A new project may be
   declined; do not claim existing users, signed releases or sponsorship.

Application description:

SegQ Wallet is an MIT-licensed experimental desktop application for local PQSB
vault generation and backup restoration, combined with public Bitcoin balances
and inscription ownership tracking. It bundles only the licensed lock components
from EspressoSystems/PQSB and keeps all private backup material local. The app has
six interface languages and an opt-in network model. We seek free signing for our
own reviewed Windows release artifacts, built by the repository's CI workflow.
Our documentation clearly identifies unsigned/research status and outstanding
security validation; we do not claim production safety or a completed audit.
