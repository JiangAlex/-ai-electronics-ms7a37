from pathlib import Path

for p in sorted(Path("/home/alex_chiang/ai-electronics-ms7a37/logs/queue/answers").glob("*")):
    tgt = p.readlink() if p.is_symlink() else "-"
    print(p.name, "| symlink=", p.is_symlink(), "| exists=", p.exists(),
          "| target=", tgt)
