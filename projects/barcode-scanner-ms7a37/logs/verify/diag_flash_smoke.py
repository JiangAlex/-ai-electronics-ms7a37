from pathlib import Path

A = Path("/home/alex_chiang/ai-electronics-ms7a37/logs/queue/archive")
for cat in ("completed", "obsolete"):
    for rid in ("flash", "smoke"):
        p = A / cat / rid
        print(f"{cat}/{rid}: exists={p.exists()} is_dir={p.is_dir()} "
              f"is_symlink={p.is_symlink()}")
        if p.exists():
            print("   children:", [c.name for c in p.iterdir()])
print()
print("obsolete/ 下所有項目:")
for p in sorted((A / "obsolete").iterdir()):
    print(f"  {p.name}: is_dir={p.is_dir()} symlink={p.is_symlink()}")
