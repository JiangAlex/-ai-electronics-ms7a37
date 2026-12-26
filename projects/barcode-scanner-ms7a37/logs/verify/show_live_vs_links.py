from pathlib import Path

Q = Path("/home/alex_chiang/ai-electronics-ms7a37/logs/queue")

real_states = [p.name for p in Q.glob("*.state.json") if not p.is_symlink()]
real_req = [p.name for p in (Q / "requests").glob("*.json") if not p.is_symlink()]
link_states = [p.name for p in Q.glob("*.state.json") if p.is_symlink()]
link_req = [p.name for p in (Q / "requests").glob("*.json") if p.is_symlink()]
link_dirs = sorted(p.name for p in Q.iterdir() if p.is_symlink())
real_dirs = sorted(p.name for p in Q.iterdir() if p.is_dir() and not p.is_symlink())

print("實體 state 檔:", real_states)
print("實體 request 檔:", real_req)
print()
print("symlink state 數:", len(link_states))
print("symlink request 數:", len(link_req))
print("symlink 目錄數:", len(link_dirs))
print("實體目錄:", real_dirs)
