# refind-momone-readable

rEFInd 0.14.2 のブートメニューを、画像の右側の白い余白に寄せることはできない。メニュー位置は固定のため、代わりに「メニューが固定表示される位置に合う背景画像」を集め、アイコンにカーネル名を埋め込んで識別できるようにしたもの。

## このリポジトリに入っているもの

- 適用済み **A1** テーマ一式 `improved/`（`background.png` にブラーとフロストパネルを合成済み、`icons/` は全アイコンにカーネル名ラベル付き）
- 再現用のシミュレータとテスト、座標仕様と評価の全記録（`REPORT.md` / `DESIGN-readability.md`）

ESP へコピーした内容は `improved/` と同一。ESP 自体はこのリポジトリの外にある。実機確認で判明した rEFInd 側のエントリ重複への設定回避策は `improved/refind.conf-workaround.conf` に記録している。

## プレビュー（実機に近いFHD近似レンダー）

rEFInd 0.14.2 のレイアウト定数とQEMU検証をもとに、実機写真と同じエントリ順（Windows / pf / linux / LTS）、現在の4+4件構成、timeout 5 で合成した1920×1080の近似画像。実機のESP容量は1 GiBだが、選択名はポインタ有効時の起動直後仕様で非表示なため画像には出ない。QEMU検証用の `timeout 999` や `159 MiB FAT volume`、QEMUだけに出る5件目は除いている。実機撮影ではない。

[![適用済みA1の実機近似FHDレンダー（1600x900）](final-renders/a1_readable.jpg)](final-renders/a1-realistic-fhd.png)

従来の候補比較シートは `final-renders/` と `REPORT.md` に残している。

## 適用状態（ESP `/boot/EFI/refind/`）

ESP に **A1 テーマを適用済み**（2026-11-21）。適用前のファイルは `/boot/EFI/refind/backups/20261121-182453/` にある。実機写真での問題確認とQEMU検証は済んでいるが、回避策適用後の実機再起動確認はまだ行っていない。

- `refind.conf`: `include themes/MomoneChinoi-readable/theme.conf`
- `themes/MomoneChinoi-readable/`: A1 背景とラベル入りアイコン
- `themes/MomoneChinoi-readable/icons/vmlinuz-linux*.png`: カーネル名入りに差し替え
- `/boot/vmlinuz-linux*.png`: rEFIndがローダーと同じ場所から探すESPルート側にも配置済み
- `refind.conf`: fallback loader を `dont_scan_files + D5F5BA1A-272A-4E38-83D5-C12F91017B44:/EFI/BOOT/BOOTX64.EFI` で除外し、`showtools` はArch版rEFIndの既定ツール残留を避ける12項形式に調整済み

## ディレクトリ

| パス | 内容 |
|---|---|
| `simulate_refind.py` | 背景画像に rEFInd メニューを重ねて再現レンダーする CLI |
| `render_realfhd.py` | 現在の実機構成に近い1920×1080近似レンダーを生成する CLI |
| `readability_assets.py` | カーネル名アイコンの生成・背景のブラー/パネル効果 |
| `improved/` | 適用済み A1 テーマの一式（ESP へコピーした内容） |
| `base-icons/` | ESP 変更前の原版アイコン。再現の基準 |
| `tests/test_readability.py` | 再現の座標・バリアント・既存出力の回帰を検査するテスト |
| `improved/refind.conf-workaround.conf` | 実機で確認した未知OSエントリとツール重複への `refind.conf` 側の回避策 |
| `final-renders/` | 実機近似FHDレンダー、従来AとA1/A2/A3の比較シート |
| `REPORT.md` | 候補収集・座標仕様・評価の全記録 |
| `DESIGN-readability.md` | 可読性改善の設計（A1 採用の経緯） |

`candidates/`（31枚）と `renders/`（不採用案を含む全レンダー）はリポジトリに含めていない。danbooru/pixiv/YouTube 由来の第三者著作物のため。出典 URL は `REPORT.md` に残している。

## テスト

```bash
python3 -m unittest tests/test_readability.py -v
```

ESP への書き込みは行わない。再起動もしない。

## 注意

- 背景は桃寝ちのい（Momone Chinoi）の二次創作素材。商用利用や再配布の権利はない
- `base-icons/os_win8.png` は rEFInd 0.14.2 同梱アイコンの複製で、AwOken 2.5 `live1.png` 由来。作者は Alessandro Roncone (alecive)、ライセンスは [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)（出典: rEFInd `icons/README` / [AwOken](http://alecive.deviantart.com/art/AwOken-163570862)）
- rEFInd の標準では選択名は長さに応じた縮小描画がない。長いエントリ名は再現と実機で見え方が異なる
