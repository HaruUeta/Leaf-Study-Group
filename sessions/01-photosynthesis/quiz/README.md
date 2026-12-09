# 光合成の基礎｜小休止の6問

講義PDF p.27で使います。前半（pp.7–26）の葉緑体の構造と光化学系II・b₆f複合体が出題範囲です。

| 使う場面 | 開くファイル |
| --- | --- |
| 参加者に投影する | [問題PDF・6ページ](quiz.pdf) · [1問ずつの完成PNG](cards/) |
| 回答後に説明する | [全選択肢・正答・解説・該当ページ](answers.md) |
| Kahootの中央に図を入れる | [図だけのPNG・6枚](media/) |
| Kahootの回答欄に画像を入れる | [選択肢PNG・24枚](choices/) |

たとえばQ01では中央に `media/Q01.png`、回答欄1〜4に順に `choices/Q01_1.png` ～ `choices/Q01_4.png` を入れます。問題文と正解位置は司会者用の解説にあります。

**編集用**　[questions.json](questions.json) の `correct` は1始まりの回答欄番号です。問題・選択肢・解説を変更したら、リポジトリのルートで `python3 tools/rebuild_quiz.py` を実行すると、画像・PDF・正答解説をまとめて再生成できます。再生成には `rsvg-convert` と日本語フォントを使用します。Ubuntu系では `sudo apt-get install librsvg2-bin fonts-noto-cjk` で用意できます。

[第1回の資料一覧](../README.md)
