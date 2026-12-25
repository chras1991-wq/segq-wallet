# Bonsai project status

Main site: https://segq.vercel.app/ (display name Bonsai; the existing hostname is
retained). This independent project is not affiliated with Valar Group, Zcash,
or the authors of the research protocols it references.

## Implemented transition

- Replace the collectible catalog, presale, membership promotion and ordinary
  wallet connection flow with a Bonsai token/privacy research site.
- Retire new collectible mint/payment APIs and ordinary BTC send gateways.
  Preserve token-authenticated historical order reads and local encrypted backup
  export. Existing local keys, order records and on-chain assets are not erased.
- Restrict the new profile tool to the official experimental Bonsai reference
  key generator, pinned to `zpq-blake2-160 0.5.0-alpha.1`.
- Generate independent random secret/public-seed inputs in a local worker and
  export an AES-256-GCM, PBKDF2-SHA256 (600,000 iterations) encrypted backup.
  Decryption/import recomputes and compares the public key with that reference.
- No private-material uploads, third-party fonts, app analytics scripts,
  extension connection or automatic address queries. Hosting access logs are
  outside this application's local-only claim. Public Bitcoin activity remains
  public; shielded transfers and absolute anonymity are not implemented.

## Token plan

The target chain is Bitcoin mainnet and the **planned total is 21,000,000 tokens**.
Runes is a candidate, not a finalized user-approved issuance protocol. No token
has been etched or broadcast, no name availability is claimed, and no allocation,
divisibility, mint schedule, premine or price has been invented. Those fields are
unset in `web/public/token-plan.json`. There is no live sale, balance or deposit.

## Wallet boundary

Bonsai/ZIP 274 is an experimental Zcash signature proposal. A local Bonsai
public-key profile is not a Bitcoin deposit address or spendable Bitcoin wallet.
The app never substitutes ordinary secp256k1 keys when PQ integration is absent.
The adapter exports key generation and public reference-vector checks only,
not an arbitrary signing or transaction API. PQSB spending, Bitcoin consensus
integration, token transfers and future one-use signature retirement remain
unfinished. Earlier one-time ordinary-wallet code is retained only as history.

Existing user requirements prohibit a permanent wallet signing root. New
profiles are independent CSPRNG keys, not children of a reusable HD root. Backups
are per-profile. The one-use intent policy is metadata for future integration;
no transaction exposure or signing operation is currently offered by this tool.

## Provenance and verification

The native Rust adapter tests verify a public upstream signature, reject a
modified signature, and sign/verify public test inputs. The compiled WASM checks
the same reference vector, deterministic derivation, differing seed inputs and
transport clearing. The public-key binary was validated against its upstream
Git blob after obtaining its exact hex encoding from `vectors/kat.json`; the
message and signature blobs were also hash-checked.

Successful build: https://github.com/chras1991-wq/segq-wallet/actions/runs/51700623370
Build source: `3d0de58a00e941fdf3b9f264de972321991d284c`.
WASM SHA256: `78578ce28078989c60996754c0660ee201235c144ab01ea3ddc21cc392b0fb38`.

Six route/token-plan checks and three worker profile checks pass. Local UI
creation and encrypted export were exercised, with 390px and 1280px layout
checks. No independent security audit or funded Bitcoin transaction is claimed.

## Primary references

- https://github.com/valargroup/bonsai
- https://zips.z.cash/zip-0274
- https://github.com/EspressoSystems/PQSB
- https://docs.ordinals.com/runes.html
- https://csrc.nist.gov/pubs/fips/204/final
- https://csrc.nist.gov/pubs/fips/205/final
- https://csrc.nist.gov/pubs/sp/800/208/final
- https://github.com/bitcoin/bips/blob/master/bip-0360.mediawiki

