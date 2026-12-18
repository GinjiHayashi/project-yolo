# Data Model: 画像ごとの保存先フォルダとHEIC形式への対応

```text
入力画像 → 検出結果 → 結果のフォルダ(描画した画像、CSVファイル)
```

検出結果の項目と実行条件は、spec 001の[data-model.md](../001-image-object-detection/data-model.md)から
変えない。ここでは、変わる部分だけを示す。

## 入力画像

| 項目 | 内容 |
|---|---|
| パス | 利用者が指定したファイル |
| 形式 | JPEG、PNG、HEIC(拡張子は`.jpg`、`.jpeg`、`.png`、`.heic`。大文字と小文字を区別しない) |
| 画像名 | ファイル名から拡張子を除いたもの。例: `IMG_0123.HEIC` → `IMG_0123` |

**検証**: ファイルが存在し、対応する拡張子で、画像として最後まで読み込める。`.heif`は対応しない形式
としてエラーにする。

**向き**: 撮影時の向きの情報を持つ場合は、正しい向きに直してから検出する。形式によらず同じである。

## 結果のフォルダ

| 項目 | 内容 |
|---|---|
| 場所 | `outputs/<画像名>/` |
| 中身 | しきい値の組ごとに、描画した画像とCSVファイルの2つ |
| 作る時期 | 検出が終わり、結果を保存する直前。なければ`outputs/`ごと作る |

```text
outputs/
├── street/
│   ├── street_conf0.25_iou0.5_detected.png
│   ├── street_conf0.25_iou0.5_detections.csv
│   ├── street_conf0.5_iou0.5_detected.png
│   └── street_conf0.5_iou0.5_detections.csv
└── IMG_0123/
    ├── IMG_0123_conf0.25_iou0.5_detected.png
    └── IMG_0123_conf0.25_iou0.5_detections.csv
```

- 同じ画像名と同じしきい値の組で実行すると、以前のファイルを上書きする。`street.jpg`と`street.heic`の
  ように拡張子だけが異なる画像も、これに含まれる。
- 変更前の形式で`outputs/`直下に保存された結果は、そのまま残る。
