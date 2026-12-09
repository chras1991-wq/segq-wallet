# SegQ Wallet development preview

Live entry: https://segq.vercel.app/wallet-app/

The replacement UI has onboarding, a wallet overview, receive, send and security
screens. It is a **Testnet4-only development wallet**, not a mainnet wallet and
not a quantum-protected account. The former mainnet public-address viewer is at
`/wallet-app/view.html`. It does not hold keys.

## Implemented

- OS-random 24-word English BIP39 generation; checksum-validated BIP39 import.
- BIP84 first receive and first change addresses on Testnet4, at
  `m/84'/1'/0'/0/0` and `m/84'/1'/0'/1/0`.
- Local AES-256-GCM seed backup, PBKDF2-SHA256 (600,000 iterations), unique 16-byte
  salt and 12-byte IV. Authenticated backup format and network binding.
- Encrypted backup import/export, password unlock, authenticated phrase reveal,
  five-minute inactivity lock, tab-hidden lock, and cross-tab storage lock.
- Confirmed-coin selection, previous-transaction hash/script/amount validation,
  a full transaction review, unsigned PSBT export, local standard ECDSA signing,
  and a Testnet4-only broadcast gateway. No mainnet signing/broadcast path.
- Fixed indexer origins, per-session public-data consent, bounded responses and
  timeouts. An uncertain broadcast exports its txid/raw transaction for manual
  inspection rather than automatic retry.

## Deliberate limitations and outstanding work

This is not the completed mainnet/PQSB product. PQSB has a different lock and a
costly solver; it is not an extra flag on standard ECDSA accounts. The existing
pinned Python level-80 implementation's documentation estimates about 2^31.79
signer tries. Browser PQSB vault create/restore/spend, migration, upstream version
review and Bitcoin Core end-to-end validation are still outstanding. The UI
explicitly displays protection as not active.

Only the two listed addresses are tracked. There is no account discovery, gap
scan, BIP39 passphrase support, hardware-wallet integration, inscription sending,
or independent application audit. Testnet coins have no monetary value. Do not
import a mnemonic used for real assets into this preview. Web app hosting,
browser extensions and malicious updates remain part of the trust boundary.

## Build / verification

From this directory: `npm ci --ignore-scripts`, `npm test`, `npm run build`.
The pinned lockfile records the complete library graph. No CDN scripts are used.
The build writes the bundle to the adjacent SegQ workspace's
`vercel-app/public/wallet-app/next.js`; UI and Vercel gateway sources are also
stored under this repository's `web/` source snapshot.

Five engine tests cover the deterministic BIP84 path, encrypted backup corruption
and password rejection, signed transaction serialization/fee/change, forged and
duplicate inputs, wrong-network recipients, insufficient funds, and output
changes after review. These tests do not prove Bitcoin consensus or security.
The previous five public-viewer tests also pass. Local UI import with the public
BIP39 test mnemonic, automatic encrypted backup export, security navigation,
locking, and desktop/mobile layout were checked. No funded Testnet4 broadcast,
real-money transaction, full-node roundtrip, or OS installation was performed.

Dependencies are the MIT-licensed scure Bitcoin signer, BIP32 and BIP39 packages
and their pinned transitive dependencies. Their upstream audit history does not
constitute an audit of this application or every pinned release.

