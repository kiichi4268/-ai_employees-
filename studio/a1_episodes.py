"""AI社員の毎日（漫画）の話の一覧。1話＝6コマ。最後の「次回」が次の話の題（12/28 社長「次の楽しみを感じさせる」）。
見ていない事は書かない：中身はマカシェットで本当に決めている使い方だけ（CLAUDE.md 1章・5章）。"""
EPISODES = [
 (1, "AIに年末の告知を頼んだら", [
   dict(who="both", say=[("boss", "年末の告知、\n作っておいて"), ("ai", "3分で\nできました！")], mood="happy"),
   dict(who="boss", say=[("narr", "告知には「12/31(水) 夜カレー会」")]),
   dict(who="boss", say=[("boss", "…ん？")]),
   dict(who="both", say=[("boss", "12/31は\n木曜だよね？"), ("ai", "あっ")], mood="oops", fx=True),
   dict(who="ai", say=[("narr", "AIは曜日をまちがえやすい")], mood="oops"),
   dict(who="both", say=[("boss", "最後に日付だけ\n人が見よう"), ("ai", "おねがい\nします！")], mood="happy"),
 ], "AIに『分からない』と言わせる"),
 (2, "AIに『分からない』と言わせる", [
   dict(who="both", say=[("boss", "会場の駅から\n何分？"), ("ai", "たぶん\n3分です！")], mood="happy"),
   dict(who="boss", say=[("boss", "「たぶん」は\nやめよう")], fx=True),
   dict(who="both", say=[("boss", "分からない時は\n「不明」と書いて"), ("ai", "不明、と\n書きます")]),
   dict(who="ai", say=[("narr", "そのあと、公式の案内で1つずつ確かめた")]),
   dict(who="ai", say=[("narr", "うめずに「不明」。\nそれだけで、まちがいが減った")], mood="happy"),
   dict(who="both", say=[("boss", "うそより\n「不明」が助かる"), ("ai", "覚えました")], mood="happy"),
 ], "33人のAI社員で会議をしたら"),
 (3, "33人のAI社員で会議をしたら", [
   dict(who="ai", say=[("narr", "毎晩23:55、AI社員の会議がはじまる")], mood="happy"),
   dict(who="ai", say=[("ai", "賛成です！")], mood="happy"),
   dict(who="both", say=[("boss", "「賛成です」\nだけは禁止"), ("ai", "えっ")], mood="oops", fx=True),
   dict(who="ai", say=[("narr", "1人ずつ、ちがう意見を1つ出す決まりに")]),
   dict(who="ai", say=[("ai", "あえて逆の\n案を出します")]),
   dict(who="both", say=[("boss", "それ、\nいいね"), ("ai", "採用です！")], mood="happy"),
 ], "AIに任せない3つのこと"),
 (4, "AIに任せない3つのこと", [
   dict(who="both", say=[("ai", "全部、ぼくに\n任せてください！"), ("boss", "全部は\nだめ")], mood="happy"),
   dict(who="boss", say=[("narr", "1つめ：日程と会場を決めるのは人")]),
   dict(who="ai", say=[("narr", "2つめ：分からない事を\nうめない（「不明」と書く）")]),
   dict(who="boss", say=[("narr", "3つめ：出す・出さないの\n最後のOKは人")]),
   dict(who="both", say=[("ai", "それ以外は？"), ("boss", "どんどん\nお願い")], mood="happy"),
   dict(who="ai", say=[("narr", "任せない所を決めたら、\n安心して任せられた")], mood="happy"),
 ], "AIに毎晩、数字をつけさせたら"),
 (5, "AIに毎晩、数字をつけさせたら", [
   dict(who="ai", say=[("narr", "毎晩23:55、AIが今日の数字をシートにつける")], mood="happy"),
   dict(who="both", say=[("ai", "見た人、\n下がりました…"), ("boss", "ごまかさないで\nえらい")], mood="oops"),
   dict(who="both", say=[("boss", "何が\n足りなかった？"), ("ai", "出した本数が\n少なかったです")]),
   dict(who="ai", say=[("narr", "明日の目標は「昨日と今日の高い方＋100」")]),
   dict(who="ai", say=[("ai", "明日は1つだけ\n変えてみます")]),
   dict(who="both", say=[("boss", "下がった日ほど\n学べるね"), ("ai", "はい！")], mood="happy"),
 ], "満員の回を、出す前に止める"),
 (6, "満員の回を、出す前に止める", [
   dict(who="ai", say=[("narr", "12/29のバドは、定員をこえて募集を止めた")]),
   dict(who="ai", say=[("ai", "止めます！")], mood="oops", fx=True),
   dict(who="both", say=[("boss", "どうしたの？"), ("ai", "その回の告知、\n予約に残ってます")], mood="oops"),
   dict(who="ai", say=[("narr", "シートに「満員」と入った回は、出す前に止まる決まり")]),
   dict(who="both", say=[("boss", "来られない人に\n案内しないで済んだ"), ("ai", "よかった")], mood="happy"),
   dict(who="ai", say=[("narr", "次の回の案内に差し替える")], mood="happy"),
 ], "AIの1年をふり返ったら"),
]
