# SegQ one-time-key wallet, version 2

Main site: https://segq.vercel.app/ �� choose **Wallet**.
Wallet: https://segq.vercel.app/wallet-app/

This is a Testnet4 development preview. Mainnet assets remain view-only at
`/wallet-app/view.html`. Mainnet signing, inscription sending and integrated PQSB
protection are not implemented. One-time ordinary Bitcoin signatures do not
constitute post-quantum protection or an application audit.

## Key lifecycle

The active browser bundle is built from `src/once-app.js` and `src/once.js`.
Every signing key is independently sampled by the scure signer CSPRNG helper.
There is no HD root, mnemonic, xprv or permanent signing key in a version 2 wallet.
The old version 1 seed-wallet source is retained only for reference and its
regression tests; it is not bundled into the active app. Existing encrypted
version 1 browser data is preserved and can be exported, not silently converted.

1. A new wallet creates an independent P2WPKH receiving key.
2. When Refresh observes a deposit, that address becomes funded and a new
   independent receiving key is created. The previous key may sign once.
3. A transfer gathers **all** currently reported outputs on the unused keys,
   checks original transactions and previous address-use counts, refuses pending
   deposits, and rechecks the full output set before signing. The current limit
   is 20 outputs; larger sets are rejected rather than partially spent.
4. Before signing, input keys become `used`, change gets an independent new key,
   and the encrypted reservation is saved. Web Locks serialize storage changes;
   a compare-before-write check rejects a stale tab. A public revision/use journal
   rejects older backups on the same browser profile.
5. Exactly one transaction is signed. The encrypted pool and exact signed bytes
   are saved and exported before the user can broadcast. Retransmission uses the
   same signed bytes. Fee replacement with another signature is unsupported.
6. Used keys cannot sign again through the app. Refresh removes their secrets
   from the **current** encrypted pool only after the transaction is reported
   confirmed and their addresses have no remaining outputs. Until then they are
   frozen, encrypted recovery records, not active signing keys.

Backups use AES-256-GCM, fresh 16-byte salts, fresh 12-byte IVs, PBKDF2-SHA256
(600,000 iterations), and authenticated format/network binding. The password is
an encryption credential, not a Bitcoin signing key. Every new key requires an
updated backup; a single old backup cannot regenerate future random keys.

## Boundaries

Exported old backups cannot be remotely erased. Another device restoring an old
backup cannot discover an unpublished signature or a lost local journal. Chain
checks detect reported past spends, not signatures made elsewhere. JavaScript
does not guarantee physical erasure from memory, storage history, swap or files.
The policy therefore describes enforced behavior of this app and its current
state, not a universal guarantee against backup reuse or external software.

Never fund old addresses. A late deposit can leave a frozen address requiring
manual recovery; the app will not sign a second transaction with that key. A crash
after reservation but before durable signed-byte storage leaves that key frozen
for recovery instead of silently permitting another signature. Current limits
are 100 total key records and one pending transfer. There is no cross-device sync,
independent Bitcoin node verification, funded end-to-end broadcast test or audit.

The Testnet4 gateway requires the v2 policy marker, so stale version 1 browser
clients cannot accidentally broadcast through this gateway. This marker is an
upgrade guard, not server-side proof of one-time key use.

## Build / checks

`npm ci --ignore-scripts`, `npm test`, `npm run build`.
The build writes the adjacent site's `vercel-app/public/wallet-app/next.js`.
Pinned npm dependencies are bundled locally; no CDN crypto scripts are used.

Twelve engine tests cover independent keys, receive rotation, one-time signing,
change destinations, crash reservations, removal of retired secrets, encrypted
pool/pending-byte restoration, password/tampering rejection, forged/duplicate
inputs, network mismatches, and transaction mutation. Five of these retain the
previous seed-wallet engine's regression coverage. Local UI creation, encrypted
export, receiving-page navigation, locking, 1280px desktop and 390px mobile widths
were checked. This is not a security audit or consensus validation.

The `web/` directory contains the site's public wallet UI and gateway snapshot.
Main-site integration patches are documented separately in `SITE-INTEGRATION.md`.

