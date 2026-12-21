#!/usr/bin/env python3
"""Point gen_agents.py at the firmware workspace inside the project only.

Why this is needed (2026-12-21):
  The firmware workspace was copied into
  projects/esp32s3-barcode-scanner/05_firmware/repo/ - it holds the same
  96 commits, the same working tree, the same build cache. The old path
  ~/projects/esp32s3-barcode-scanner stays as an untouched backup.

  A previous patch made gen_agents.py grant BOTH places. That is wrong:
  the same relative path (src/, lib/, docs/ ...) would then exist twice in
  the sandbox and the firmware agent could write into the backup by
  accident. The owner decided the old path must stay untouched.

This script makes the firmware role grant only the copy inside the
project. It is idempotent: running it twice changes nothing.

Usage:  python3 patch_gen_agents_fw_only.py
"""
from __future__ import annotations

import sys
from pathlib import Path

TARGET = Path("/home/alex_chiang/ai-electronics-ms7a37/tools/scripts/gen_agents.py")

OLD_BLOCK = """    if profile == "orgarch-fw":
        # whole firmware repo except .git / .env / build cache (roots may be files or dirs)
        for fw_repo in (FW_REPO, FW_REPO_BACKUP):
            if fw_repo.exists():
                roots += [str(x) for x in sorted(fw_repo.iterdir())
                          if x.name not in (".git", ".env", ".pio")]
"""

NEW_BLOCK = """    if profile == "orgarch-fw":
        # 2026-12-21 (owner): the workspace now lives inside the project;
        # the old path stays an untouched backup and is deliberately NOT
        # granted - granting both would let the agent write into the
        # backup by accident.
        if FW_REPO.exists():
            roots += [str(x) for x in sorted(FW_REPO.iterdir())
                      if x.name not in (".git", ".env", ".pio")]
"""

OLD_COMMENT = """# 2026-12-21: the owner intended the firmware repo to live inside the
# project (Redmine #157, 2026-12-15), but 05_firmware/repo/ was never
# populated - it holds only .gitkeep. The workspace that actually holds
# the work is ~/projects/esp32s3-barcode-scanner (own .git, own
# platformio.ini, clean tree). Both are granted, so the agent can write
# into the workspace wherever it really is.
"""

NEW_COMMENT = """# The firmware workspace. 2026-12-21: it was copied into the project
# (same 96 commits, same working tree, same build cache). The old path
# ~/projects/esp32s3-barcode-scanner stays as an untouched backup and is
# deliberately not granted - granting both would put the same relative
# path (src/, lib/, docs/ ...) into the sandbox twice.
"""


def main() -> int:
    if not TARGET.exists():
        print(f"not found: {TARGET}")
        return 1
    text = TARGET.read_text(encoding="utf-8")

    if NEW_BLOCK in text:
        print("already patched - nothing to do")
        return 0

    if OLD_BLOCK not in text:
        print("ERROR: could not find the roots block to patch.")
        print("The file must contain:")
        print(OLD_BLOCK)
        return 1

    text = text.replace(OLD_BLOCK, NEW_BLOCK, 1)
    print("patched the roots block")

    if OLD_COMMENT in text:
        text = text.replace(OLD_COMMENT, NEW_COMMENT, 1)
        print("patched the comment")

    TARGET.write_text(text, encoding="utf-8")

    # The file must still parse.
    import ast
    ast.parse(text)
    print("AST OK")
    print()
    print("next: python3 tools/scripts/gen_agents.py roots")
    print("then:  for p in pm rd product ceo qa fw; do systemctl --user restart ms7a37-gw@$p; done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
