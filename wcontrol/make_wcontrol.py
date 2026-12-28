#!/usr/bin/env python3
"""
Build T-wcontrol.py from the files on disk.

Usage:
    python make_wcontrol.py
        pack the default list, from this directory

    python make_wcontrol.py --dir PATH
        pack PATH (skips state, protocol, regressions, __pycache__, the installer)

    python make_wcontrol.py --from manifest.txt
        pack the files and directories named in the manifest, one per line
        lines starting with # are ignored; directories are included recursively

    python make_wcontrol.py --out OTHER.py
        write the installer to another name
"""

from __future__ import annotations

import argparse
import base64
from pathlib import Path

DEFAULT = [
    "banking_spec.t",
    "README.md",
    "protocol.py",
    "generator.py",
    "worker_process.py",
    "supervisor_engine.py",
    "run_system.py",
    "make_wcontrol.py",
    "banks",
]
SKIP_DIRS = {"state", "protocol", "regressions", "proposals", "__pycache__", ".git", "Tparser"}
SKIP_FILES = {"T-wcontrol.py", "T-system.py"}


def collect(root: Path, entries: list[str]) -> list[Path]:
    found: list[Path] = []
    for entry in entries:
        if Path(entry).name in SKIP_DIRS:
            continue
        path = (root / entry).resolve()
        if not path.exists():
            print(f"missing: {entry}")
            continue
        if path.is_file():
            found.append(path)
        else:
            for child in path.rglob("*"):
                if not child.is_file():
                    continue
                if any(part in SKIP_DIRS for part in child.relative_to(path).parts):
                    continue
                if child.name in SKIP_FILES:
                    continue
                found.append(child)
    return found


def collect_dir(root: Path) -> list[Path]:
    found = []
    for child in root.rglob("*"):
        if not child.is_file():
            continue
        rel = child.relative_to(root)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        if child.name in SKIP_FILES:
            continue
        found.append(child)
    return found


def read_manifest(path: Path) -> list[str]:
    lines = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        lines.append(line)
    return lines


def build(files: list[Path], root: Path, out: Path) -> None:
    files_b64 = {}
    for path in sorted(files):
        rel = str(path.relative_to(root)).replace("\\", "/")
        files_b64[rel] = base64.b64encode(path.read_bytes()).decode("ascii")
    lines = [
        "#!/usr/bin/env python3",
        '"""',
        "T-wcontrol.py",
        "Self-extracting banking control package.",
        "    python T-wcontrol.py",
        "    python run_system.py",
        '"""',
        "import base64",
        "from pathlib import Path",
        "FILES_B64 = {",
    ]
    for name, b64 in files_b64.items():
        lines.append(f'    "{name}": "{b64}",')
    lines += [
        "}",
        'def install(target="."):',
        "    base = Path(target)",
        "    base.mkdir(exist_ok=True)",
        '    print("Installed:")',
        "    for rel, b64 in FILES_B64.items():",
        "        dest = base / rel",
        "        dest.parent.mkdir(parents=True, exist_ok=True)",
        "        dest.write_bytes(base64.b64decode(b64))",
        '        print(f"  {rel}")',
        "    for d in ('state', 'protocol', 'regressions', 'proposals'):",
        "        (base / d).mkdir(exist_ok=True)",
        "    for cand in (Path(__file__).resolve().parent / 'T-system.py', base.resolve() / 'T-system.py', base.resolve().parent / 'T-system.py'):",
        "        if not (base / 'Tparser').exists() and cand.exists():",
        "            import importlib.util",
        "            spec = importlib.util.spec_from_file_location('t_system_installer', cand)",
        "            mod = importlib.util.module_from_spec(spec)",
        "            spec.loader.exec_module(mod)",
        "            mod.install(str(base), full=False)",
        "            break",
        '    print(f"into {base.resolve()}/")',
        '    print("Run: python run_system.py")',
        'if __name__ == "__main__":',
        "    import sys",
        '    install(sys.argv[1] if len(sys.argv) > 1 else ".")',
        "",
    ]
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {out.resolve()} ({out.stat().st_size} bytes, {len(files_b64)} files)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build T-wcontrol.py")
    parser.add_argument("--dir", help="pack this directory")
    parser.add_argument("--from", dest="manifest", help="manifest of files and directories")
    parser.add_argument("--out", default="T-wcontrol.py", help="output installer name")
    args = parser.parse_args()

    here = Path(__file__).resolve().parent
    if args.manifest:
        root = Path(args.manifest).resolve().parent
        files = collect(root, read_manifest(Path(args.manifest)))
    elif args.dir:
        root = Path(args.dir).resolve()
        files = collect_dir(root)
    else:
        root = here
        files = collect(root, DEFAULT)
    build(files, root, Path(args.out).resolve() if Path(args.out).is_absolute() else here / args.out)


if __name__ == "__main__":
    main()
