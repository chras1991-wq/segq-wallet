# SegQ Wallet web companion

Live app: https://segq.vercel.app/wallet-app/

Free installable public-address companion. Open in Edge or Chrome and use the browser install command. On iOS use Safari Share → Add to Home Screen. The in-app browser may not expose installation.

View-only: no key generation, secret import, signing, or spending. Offline PQSB vault tools remain a separate experimental desktop application. No certified quantum safety is claimed.

Public native SegWit and Taproot addresses are checksum-validated. Network requests begin after per-session consent. Only the public address is saved in localStorage. The service worker caches the shell only, never balances or API responses. HTTPS hosting logs may contain the public address sent as a query parameter. The Forget button removes browser storage, not third-party server logs.

Balance/history: fixed mempool.space and Blockstream indexers with timeout and fallback. SegQ: issuance registry matched to ordinals.com ownership and confirmed unspent Bitcoin outputs. Empty issuance registry yields no matches; failed, conflicting, incomplete or unconfirmed ownership evidence yields unavailable, not zero. Indexer-reported ownership is not full-node verification. Public indexers can be unavailable, rate-limited or lagging.

Run `npm test` in this directory with Node 24. Five tests cover checksum mutations, amount validation, confirmed unspent ownership, reservations, and incomplete/conflicting records. Live public-address balance and activity queries and a 390px mobile viewport were checked. Desktop OS installation and offline operation were not end-to-end tested.

This directory is a source snapshot of additions to the existing SegQ deployment. The production site retains its mint proxy, collection and other routes. Merge these files into that site rather than replacing its existing configuration. Desktop code-signing approval is separate and has not been obtained.
