# Does staging the desktop proxy register WinAwdlRadio?

The [desktop INF](../driver/regproxy/winawdl_regproxy.inf) declares [ClassInstall32](https://learn.microsoft.com/en-us/windows-hardware/drivers/install/inf-classinstall32-section).
Windows skips this section for an existing class. When does the class first appear on a clean system, and what remains after removal?

## Baseline and stop conditions

Start each run from the same clean, disposable Windows 11 x64 (22H2 or later) VM snapshot.
Expose no matching device or physical adapter. Record the OS build, release, hashes and signer.
Keep trust settings, signature enforcement, security protections and the supported board list unchanged.
Stop on warnings, trust prompts, failed operations, unexpected bindings or inconclusive checks.
Redact evidence before sharing. Restore the snapshot instead of cleaning up by hand.

## Checks at every checkpoint

- **Class.** Look for `WinAwdlRadio` paired with `{42c93386-3172-4834-9a73-d5dbe38443f8}` in `pnputil /enum-classes`. Record the GUID key under `HKLM\SYSTEM\CurrentControlSet\Control\Class` separately. A leftover key alone does not establish registration.
- **Driver Store.** Use `pnputil /enum-drivers /files` to map `winawdl_regproxy.inf` to its published `oemN.inf` and files. Check the [assigned INF](https://learn.microsoft.com/en-us/windows-hardware/drivers/install/devpkey-device-driverinfpath) on devices. A matching candidate alone does not establish binding.
- **Certificates.** Compare each store with its own baseline. Keep the lists private. Equal counts can hide replacements. Stop on any difference.
- **Outcome.** Record exit codes and relevant redacted `%SystemRoot%\inf\setupapi.dev.log` events. Mark failed reads **unknown**. Reject a baseline containing the class, key, package or local nekodrop driver certificate.

```powershell
Get-ChildItem Cert:\LocalMachine\Root -ErrorAction Stop | Sort-Object Thumbprint | Select-Object -ExpandProperty Thumbprint
Get-ChildItem Cert:\LocalMachine\TrustedPublisher -ErrorAction Stop | Sort-Object Thumbprint | Select-Object -ExpandProperty Thumbprint
```

## A. LAN-only control

If Setup's other effects (including firewall rule changes) are outside scope, mark A **not run**.
Otherwise, check before Setup, after Setup and after uninstall. Confirm the [installer](../installer/install.ps1) reports skipping the driver and certificate, with no new proxy or class. Record **driver skipped**. This run cannot answer the staging question.

## B. Package only

1. Check a fresh baseline. Require the unchanged desktop package and an already trusted catalog verified to cover the exact INF and DLL. The [installer signature](CODE-SIGNING.md) cannot establish that. If unavailable, record **blocked**.
2. In an elevated guest console in the verified package directory, run `pnputil /add-driver .\winawdl_regproxy.inf` without `/install`. Repeat the checks. Require exactly one new matching package.
3. Reconfirm its identity, published name and absence of binding. Only then run `pnputil /delete-driver oemN.inf` with that exact published name. Never force removal. Repeat the checks and confirm the package is gone.

If [PnPUtil](https://learn.microsoft.com/en-us/windows-hardware/drivers/devtest/pnputil-command-syntax) requires a reboot, add a separate row after the guest reboot before continuing.

| Run / checkpoint | Class / key | Published INF / assigned | Root / TrustedPublisher change | Result / log |
| --- | --- | --- | --- | --- |
| A / before | | | | |
| A / after Setup | | | | |
| A / after uninstall | | | | |
| B / before | | | | |
| B / after staging | | | | |
| B / after removal | | | | |

Report the first observed registration and any residue. Attribute a cause only with supporting events.
This procedure does not test adapter takeover, Wi-Fi recovery or AirDrop.
