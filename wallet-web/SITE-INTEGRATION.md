# Main-site integration

The main site at https://segq.vercel.app/ links to the same-origin wallet at
`/wallet-app/`. The header has a Wallet entry and the first content card has
Open wallet and Mainnet assets links. The wallet header and sidebar link back.

Site changes are snapshotted in `web/public/index.html`, `web/public/museum.css`
and `web/public/museum.js`. Wallet routes, assets and the Testnet4 gateway are
snapshotted under `web/`. This is a patch source snapshot for the existing site;
it does not include the artwork payload or credentials and is not a complete
standalone clone of the main collection website.

The mainnet asset viewer remains read-only. The one-time signing implementation
is currently Testnet4-only. There is no claim of completed mainnet or PQSB
integration. A known pending signature can only be retransmitted byte for byte.

Validation: 12 engine tests and 5 public-viewer tests pass. Local creation,
encrypted export, receiving-page navigation and locking were exercised. Layout
checks at 1280px and 390px found no horizontal overflow. No funded Testnet4
broadcast, independent audit or physical-erasure guarantee is claimed.

