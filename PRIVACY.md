# Privacy

The application has no telemetry and does not require a wallet-service login.
No network reads run automatically at startup. Creating/restoring a private vault
is a local operation intended for an offline computer.

With explicit session consent, Sync sends public Bitcoin addresses to
https://mempool.space and the configured ord indexer. It reads public edition
records from https://segq.vercel.app/api/mint/editions. These services receive
network metadata and public addresses. They may retain their own server logs.
Review mempool.space's and your chosen indexer's privacy policies before syncing.
Choosing View artwork opens the public SegQ website in the system browser.

The application never uploads vault backups, secret scalars or private keys.
It persists only public labels/addresses and preferences under
`%LOCALAPPDATA%\SegQ\VaultKit`. Backups are stored in the location selected by
the user and contain plaintext secrets; use encrypted offline storage.

Sync is opt-in for each application session. Go offline stops subsequent lookups
after the current request returns; it cannot retract requests already sent.
Remote indexers require HTTPS. Local HTTP is permitted only on loopback hosts.

Windows Settings → Apps can uninstall an installed MSIX. User-selected backup
files remain under the user's control and are not automatically deleted.
