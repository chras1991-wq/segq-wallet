# Third-party notices

## EspressoSystems PQSB

The eight modules under `wallet/engine/PQSB/pqai-btc-everything/implementation-app/qsb2/`
are from revision `944bc932151ea61bfd4774b6855a36a2b96b62bb` of
https://github.com/EspressoSystems/PQSB. They retain Espresso Systems' copyright
and the MIT terms in `wallet/engine/PQSB/LICENSE`. The accompanying integrity
manifest records the SHA-256 of each shipped module.

Upstream explicitly excludes its scanner/RPC/explorer files from that license.
Those files are not included in this repository or packaged application.

## Python and Tcl/Tk

The source repository does not contain a copied Python runtime. Windows builds
bundle the official Python runtime selected by the build environment, excluding
site-packages and local path hooks. Its Python Software Foundation license and
third-party notices are copied as `runtime/LICENSE.txt` in the package. Tcl/Tk
license files remain with their bundled runtime files. Upstream runtime binaries
are not signed using this project's proposed code-signing subscription.

## Windows components

The launcher targets the Windows .NET Framework. Packaging calls Microsoft's
public Windows Appx Packaging API. The application does not alter trust stores,
disable security features or install a self-signed root certificate.
