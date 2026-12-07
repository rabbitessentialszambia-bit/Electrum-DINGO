# Electrum-DINGO 0.1.2

Search your transaction history, export it to CSV, and use a refreshed Windows interface with consistent light and dark colors.

## What's new

- **History search:** find transactions by TXID, description or displayed value. The search stays applied when the wallet refreshes.
- **CSV export:** save the currently visible transactions, including exact amounts, confirmations, UTC dates and running wallet balances. Clear the search to export all loaded history. Export happens locally and does not include recovery phrases or private keys.
- **Refreshed design:** clearer input fields, consistent light/dark palettes, and Send/Receive layouts that adapt to narrower windows.
- **Coin branding:** the standard and portable EXEs use the DINGO icon. The installer has a matching coin-themed sidebar.
- **Localization:** new controls follow the system language, with translations included in the application.

## Light and dark themes

The wallet follows the Windows **app mode**. Open **Settings → Personalization → Colors**, choose **Dark** (or set the app mode to Dark under Custom), then restart the wallet. Choose Light to switch back. There is no separate theme switch in this release.

English interface shown below, using a demonstration wallet and sample transactions.

![Light theme and searchable history](https://raw.githubusercontent.com/AltForger/Electrum-DINGO/v0.1.2/docs/screenshots/history-light-en.png)

![Dark theme and searchable history](https://raw.githubusercontent.com/AltForger/Electrum-DINGO/v0.1.2/docs/screenshots/history-dark-en.png)

## Windows x64 downloads

- [Portable](https://github.com/AltForger/Electrum-DINGO/releases/download/v0.1.2/Electrum-DINGO-0.1.2-win64-portable.exe) — run from a writable folder.
- [Setup](https://github.com/AltForger/Electrum-DINGO/releases/download/v0.1.2/Electrum-DINGO-0.1.2-win64-setup.exe) — install for the current Windows user.
- [Source code](https://github.com/AltForger/Electrum-DINGO/releases/download/v0.1.2/Electrum-DINGO-0.1.2-source.zip) — source snapshot for this release.

Existing wallet files remain compatible. Close the wallet before updating. For portable updates, keep the EXE beside your existing `Electrum-DINGO-data` folder. Keep your wallet backup.

## Validation

41 automated tests passed. Windows executable startup, embedded coin icons, installer contents and source-package consistency were checked. Form layouts were rendered with demonstration data in light and dark themes. This release does not change transaction signing or network verification.
