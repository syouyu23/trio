# REPLACEABLE // TRIO

ブラウザで遊べる音ゲー。曲・映像・譜面・UI・打音がすべて `index.html` の1ファイルに入る。

AIが作業するときは、先に [AGENTS.md](AGENTS.md) を読む。

## 直し方

1. `src.html`（画面・操作・処理）や `assets/`（素材）、`charts/`（譜面）を直す
2. `python build.py` で `index.html` を組み立てる
3. `node tools/check.cjs` で全譜面を自動チェックする

`index.html` は直接編集しない（組み立てると消える）。約77MBあるので git には記録していない。

## 中身

- `src.html` … ゲーム本体の元。`@@ファイル名@@` の所に素材が入る
- `assets/ui_*.webp` … UI画像、`assets/se_*.wav` … 打音
- `assets/small/` … 軽量化した曲と映像（ゲームに入るのはこちら）
- `charts/`・`chart_nozomi.py`・`chart_bloodyxmas.py` … 「全動おじさん」「BLOODY CHRISTMAS」の譜面とその作成スクリプト
- `tools/check.cjs` … 自動チェック、`tools/import_index.py` … 完成品の `index.html` だけ渡されたときの取り込み
- `tools/build_web.py` … サイト用に、曲と映像を別ファイルに分けて出力する
- `scripts/` … クロームUIと打音を作ったときのスクリプト（参考用。別環境のパスのままなので、ここではそのまま動かない）

## 操作

- KEYS：D / F / J / K（帯は長押し）
- DRUM：F（ドン）/ J（カッ）
- SPACE / ROULETTE：Space
- TRACE：D / F / J / K（玉と的に出る文字のキー）
- TUNNEL：奥から迫る帯が輪に重なったら D / F / J / K、白い輪は SPACE
- SLASH：輪が提灯に閉じたら D / F / J / K
- 連打：どのキーでも連打
- 1 / 2：ノーツの速さを遅く / 速く（プレイ中もOK、×0.5〜×3.0。メニューのバーでも変えられる）
- P 停止 / R リトライ / Esc メニュー
