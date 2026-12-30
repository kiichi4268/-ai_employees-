"""食事・AI の YouTube ショート・TikTok（AI47・AI48 の作り直し・12/30）。
AI 漫画（a1_episodes.py）の2話分＝6枚を、1枚7秒の縦動画にして、読み上げの声＋曲を付ける（CLAUDE.md 5章「音」）。
人（社長）は後ろ姿だけ・AI 社員はロボットなので、顔を隠す処理は要らない（AI 制作）。
使い方: cd studio && python3 make_a1_short.py 1 2  → content/account1/shorts/a1_manga_ep1-2.mp4"""
import os, sys, subprocess
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D)
sys.path.insert(0, D)
from a1_manga import episode
from a1_episodes import EPISODES
from tools.audio import add_voice_and_bgm

SEC = 7.0
# 読み上げ（1枚ごと）。数字はひらがなで（audio.py の決まり）
VOICE = {
 1: [["年末の告知、作っておいて。", "さんぷんで、できました！", "告知には、じゅうにがつ、さんじゅういちにち、水曜、夜カレー会。"],
     ["…ん？", "さんじゅういちにちは、木曜だよね？", "あっ。"],
     ["AIは、曜日をまちがえやすい。", "最後に、日付だけ、人が見よう。", "おねがいします！", "次回、AIに、わからないと言わせる。"]],
 2: [["会場の駅から、何分？", "たぶん、さんぷんです！", "たぶんは、やめよう。"],
     ["わからない時は、ふめいと書いて。", "ふめい、と書きます。", "そのあと、公式の案内で、ひとつずつ確かめた。"],
     ["うめずに、ふめい。それだけで、まちがいが減った。", "うそより、ふめいが助かる。", "覚えました。", "次回、さんじゅうさんにんのAI社員で、会議をしたら。"]],
}


def build(eps):
    out_dir = os.path.join(R, "content", "account1", "shorts"); os.makedirs(out_dir, exist_ok=True)
    tmp = os.path.join(D, "out", "a1_short"); os.makedirs(tmp, exist_ok=True)
    pages, lines = [], []
    for n in eps:
        e = next(x for x in EPISODES if x[0] == n)
        for k, im in enumerate(episode(*e)):
            p = os.path.join(tmp, f"ep{n}_{k + 1}.jpg"); im.save(p, quality=92); pages.append(p)
            t0 = (len(pages) - 1) * SEC
            for j, s in enumerate(VOICE[n][k]):
                lines.append((t0 + 0.3 + j * 1.9, s))
    # 1枚 7秒・少しずつ寄る動き・つなぎ目は 0.3 秒のフェード
    args, fl = [], []
    for i, p in enumerate(pages):
        args += ["-i", p]  # 1枚の画像を zoompan で 7秒にのばす（-loop を付けると何百倍にもなる）
        fl.append(f"[{i}:v]scale=1080:1920,zoompan=z='min(zoom+0.0004,1.04)':d={int(SEC * 30)}:s=1080x1920:fps=30,"
                  f"fade=t=in:st=0:d=0.3,fade=t=out:st={SEC - 0.3}:d=0.3,setsar=1[v{i}]")
    fl.append("".join(f"[v{i}]" for i in range(len(pages))) + f"concat=n={len(pages)}:v=1:a=0,format=yuv420p[v]")
    silent = os.path.join(tmp, "silent.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args, "-filter_complex", ";".join(fl), "-map", "[v]", "-r", "30", silent], check=True)
    out = os.path.join(out_dir, f"a1_manga_ep{eps[0]}-{eps[-1]}.mp4")
    add_voice_and_bgm(silent, lines, out=out, mood="pop", seed=47)
    print(out)
    return out


if __name__ == "__main__":
    build([int(x) for x in sys.argv[1:]] or [1, 2])
