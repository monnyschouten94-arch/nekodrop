# SPDX-License-Identifier: GPL-2.0-only
"""Write a separate Windows 11 x64 register-proxy INF for offline WDK checks."""
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INF = ROOT / "driver/regproxy/winawdl_regproxy.inf"
OLD = "NTamd64.10.0...19041"
NEW = "NTamd64.10.0.1..22000"  # VER_NT_WORKSTATION, first Windows 11 build


def render(source):
    """Apply just the reviewed changes. Keep the desktop class and board list."""
    lines = source.splitlines()

    def unique(line):
        matches = [s for s in lines if s.partition(";")[0].strip().lower() == line.lower()]
        if matches != [line]:
            raise ValueError(f"Expected exactly one {line}")
        return lines.index(line)

    maker = unique("[Manufacturer]")
    models = unique(f"[Models.{OLD}]")
    service = unique("[RegProxy.NT.Services]")
    wdf = unique("[RegProxy.NT.Wdf]")
    if not maker < models < service < wdf:
        raise ValueError("Unexpected INF section order")
    if lines[maker + 1:models] != [f"%Provider% = Models, {OLD}", ""]:
        raise ValueError("Review the manufacturer targets before changing them")
    if sum(line.strip().lower().startswith("[models") for line in lines) != 1:
        raise ValueError("Unexpected additional model section")

    # Do not silently drop new service directives when the desktop INF changes.
    current = [line for line in lines[service + 1:wdf] if line and not line.startswith(";")]
    if current != [
        "AddService = WUDFRd, 0x000001fa, WUDFRD_ServiceInstall",
        "[WUDFRD_ServiceInstall]",
        "DisplayName   = %WudfRdDisplayName%",
        "ServiceType   = 1",
        "StartType     = 3",
        "ErrorControl  = 1",
        r"ServiceBinary = %12%\WUDFRd.sys",
    ]:
        raise ValueError("Review the desktop WUDFRd service registration")

    if source.lower().count("%wudfrddisplayname%") != 1:
        raise ValueError("Review uses of the WUDFRd display name")

    lines[maker + 1] = f"%Provider% = Models, {NEW}"
    lines[models] = f"[Models.{NEW}]"
    lines[service + 1:wdf] = ["Include = WUDFRD.inf", "Needs = WUDFRD.NT.Services", ""]
    lines.pop(unique('WudfRdDisplayName = "Windows Driver Foundation - User-mode Driver Framework Reflector"'))
    return "\n".join(lines) + "\n"


def write_fixture(directory):
    # A case-insensitive filesystem can spell the same parent several ways.
    parent = directory.parent.resolve(strict=True)
    if directory.resolve() == ROOT or any(p.samefile(ROOT) for p in (parent, *parent.parents)):
        raise ValueError("Choose a new directory outside the checkout")
    data = render(INF.read_bytes().decode("ascii")).encode("ascii")
    directory.mkdir()
    target = directory / INF.name
    with target.open("xb") as out:
        out.write(data)
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="New directory outside the checkout")
    args = parser.parse_args()
    try:
        print(write_fixture(args.directory))
    except (OSError, ValueError) as error:
        parser.error(str(error))
