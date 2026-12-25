#!/usr/bin/env python3
"""
build_psych_installer.py
Packages all files in a source directory (e.g., FILES/) into a self-extracting
single-file Python installer (e.g., T-psych-installer.py).
"""

import base64
from pathlib import Path
import sys

INSTALLER_TEMPLATE = """#!/usr/bin/env python3
import base64
from pathlib import Path
import sys

FILES_B64 = {files_dict}

def main():
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    out_dir.mkdir(parents=True, exist_ok=True)
    for rel_path, b64_data in FILES_B64.items():
        dest = out_dir / rel_path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(base64.b64decode(b64_data))
        print(f"Extracted: {{dest}}")
    print(f"\\nDone! Extracted {{len(FILES_B64)}} files into {{out_dir.resolve()}}")

if __name__ == "__main__":
    main()
"""

def main():
  if len(sys.argv) < 3:
    print("Usage: python build_psych_installer.py <source_dir> <output_py>")
    sys.exit(1)

  src_dir = Path(sys.argv[1])
  out_py = Path(sys.argv[2])

  if not src_dir.is_dir():
    print(f"Error: Source directory '{src_dir}' not found.")
    sys.exit(1)

  files_dict = {}
  for file_path in sorted(src_dir.rglob("*")):
    if file_path.is_file():
      rel = file_path.relative_to(src_dir).as_posix()
      b64 = base64.b64encode(file_path.read_bytes()).decode("ascii")
      files_dict[rel] = b64

  script_text = INSTALLER_TEMPLATE.format(files_dict=repr(files_dict))
  out_py.write_text(script_text, encoding="utf-8")
  print(f"Built {out_py} with {len(files_dict)} bundled files:")
  for name in files_dict:
    print(f"  - {name}")

if __name__ == "__main__":
  main()
