"""道具が壊れていないかを全部確かめる（12/26 社長OK）。

  python3 tools/check_all.py     # 全部の .py の書き間違い（py_compile）＋ --self-test がある道具の自己テスト
push と PR のたびに GitHub Actions（tools_check.yml）が動かす。1つでも落ちたら赤くなり、Merge の前に気づける。
自己テストは本物の投稿をしない物だけ（--self-test が入っている物だけを動かす。失敗の記録帳 12/26）。
"""
import glob, os, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
files = sorted(glob.glob("tools/*.py") + glob.glob("studio/*.py") + glob.glob("studio/tools/*.py") + glob.glob(".claude/skills/*/*.py"))
bad = []
for f in files:
    try: compile(open(f, encoding='utf-8').read(), f, 'exec')
    except SyntaxError as e: bad.append(f"{f}: 書き間違い {e.msg}（{e.lineno}行）")
tests = [f for f in files if "--self-test" in open(f, encoding="utf-8", errors="ignore").read() and f != "tools/check_all.py"]
for f in tests:
    t = time.time()
    r = subprocess.run([sys.executable, "-B", f, "--self-test"], capture_output=True, text=True, timeout=600)
    last = (r.stdout.strip().splitlines() or [""])[-1][:70]
    print(f"{'OK ' if r.returncode == 0 else 'NG '} {time.time() - t:4.1f}s {f} | {last}")
    if r.returncode: bad.append(f"{f}: 自己テストが落ちた\n{(r.stdout + r.stderr)[-600:]}")
print(f"\n書き間違いを見た：{len(files)} 個／自己テスト：{len(tests)} 個")
if bad:
    print("✗ 直す所\n" + "\n".join(bad)); sys.exit(1)
print("✓ 全部 OK")
