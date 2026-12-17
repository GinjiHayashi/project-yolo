# Quickstart: 段階ごとの実行と確認

実装が1段階終わるごとに、対応する節を実行して確認する。引数と出力の詳細は
[contracts/cli.md](contracts/cli.md)、項目の意味は[data-model.md](data-model.md)を参照する。

## 準備

必要なもの: uv、curl、初回のインターネット接続、約2GBの空き容量

```bash
uv sync

# 利用状況などを開発元と同期する設定を無効にする
uv run yolo settings sync=False

mkdir -p data models

# 動作確認用の画像(パブリックドメイン)
curl -fL -A "generic-client/1.0" -o data/street.jpg \
  "https://upload.wikimedia.org/wikipedia/commons/c/c9/BUS_STRIKE_IN_WASHINGTON%2C_DISTRICT_OF_COLUMBIA%2C_DURING_MAY_1974%2C_RESULTED_IN_250%2C000_PEOPLE_HAVING_TO_FIND_ALTERNATE..._-_NARA_-_556707.jpg"

# 学習済みモデル(AGPL-3.0)
curl -fL -o models/yolo26s.pt \
  https://github.com/ultralytics/assets/releases/download/v8.4.0/yolo26s.pt

# 取得したファイルが想定どおりかを確認する
sha256sum -c <<'SUMS'
577f7ad8f1dcbd30f887ff801b65b61495b4b1b09b938ceb07b63439b7899cc7  data/street.jpg
646f8bc3fe0a656803d95c294f7852321748cb29d13466a1af8862e2db384a1b  models/yolo26s.pt
SUMS
```

**期待する結果**: どちらのファイルも`OK`と表示される。

## US1: 検出結果を画像で確認する

```bash
uv run detect.py data/street.jpg
```

**期待する結果**

- 消火栓1、車6、一時停止の標識1の、計8件が検出される。ライブラリの版や計算環境によって、件数が
  わずかに変わることがある。
- `outputs/street_conf0.25_iou0.5_detected.png`は、元画像と同じ3000×2021である。
- 手前の車と消火栓が、枠で正しく囲まれている。奥の車は小さく、文字が重なって読みにくい。

**理解の確認**: 「一時停止の標識」とされたものは、実際には何か。信頼度は、ほかの物体と比べてどうか。

**エラーの確認**: 存在しないファイルを指定すると、原因が表示され、終了コードが1になる。

## US2: 検出結果を数値で残す

```bash
uv run detect.py data/street.jpg
cat outputs/street_conf0.25_iou0.5_detections.csv
```

**期待する結果**

- 見出し行の後に8行あり、先頭は`fire hydrant`で、信頼度は約0.94になる。
- 件数、クラス、信頼度、位置が、画像の枠と対応している。
- もう一度実行しても、CSVの内容は変わらない。

**理解の確認**: 消火栓の座標は、画像のどこを指しているか。幅と高さはどう計算できるか。

## US3: しきい値を変えて結果を比べる

```bash
uv run detect.py data/street.jpg --conf 0.5
uv run detect.py data/street.jpg --iou 0.1
uv run detect.py data/street.jpg --iou 0.9
```

結果のファイルは、しきい値ごとに別の名前で保存される(例: `--conf 0.5`では
`outputs/street_conf0.5_iou0.5_detected.png`)。

**期待する結果**

| 指定 | 検出数 |
|---|---|
| なし | 8 |
| `--conf 0.5` | 5 |
| `--iou 0.1` | 7 |
| `--iou 0.9` | 11 |

**理解の確認**: `--conf 0.5`で消えた3件は、誤検出か、正しい検出か。`--iou 0.9`で増えた枠は、どこに
現れたか。

## 例外の確認(US3の完了後)

### 確認用の画像を作る

`data/street.jpg`を加工して、4枚の画像を`data/`に作る。1回だけ実行すればよい。

```bash
uv run python - <<'EOF'
from PIL import Image

image = Image.open("data/street.jpg")

# 白黒(色の情報が1つだけの画像)
image.convert("L").save("data/street_gray.png")

# 透過情報つき(RGBに透明度を加えた画像)。左端の帯を透明にする
rgba = image.convert("RGBA")
rgba.paste((0, 0, 0, 0), (0, 0, 300, image.height))
rgba.save("data/street_rgba.png")

# スマートフォンの縦向き写真と同じ状態。画素は横倒しで保存し、
# 撮影時の向きの情報(Orientation=6: 時計回りに90度回して表示する)を付ける
exif = Image.Exif()
exif[0x0112] = 6
image.transpose(Image.Transpose.ROTATE_90).save(
    "data/street_rotated.jpg", exif=exif, quality=95
)

# 壊れた画像(JPEGの先頭10万バイトだけを書き出す)
with open("data/street.jpg", "rb") as source:
    data = source.read(100_000)
with open("data/street_broken.jpg", "wb") as broken:
    broken.write(data)
EOF
```

### 確認する

| 確認すること | コマンド | 期待する結果 |
|---|---|---|
| 検出が0件 | `uv run detect.py data/street.jpg --conf 1` | 0件になる。画像は枠なし、CSVは見出し行だけで保存される |
| しきい値が範囲外 | `uv run detect.py data/street.jpg --conf 1.5` | 指定できる範囲が表示され、終了コードが2になる |
| 画像でないファイル | `uv run detect.py README.md` | 対応していない形式であることが表示され、終了コードが1になる |
| 壊れた画像 | `uv run detect.py data/street_broken.jpg` | 読み込めないことが表示され、終了コードが1になる |
| 白黒 | `uv run detect.py data/street_gray.png` | 6件(消火栓1、車5)。色の情報がないため、元の画像より少ない |
| 透過情報つき | `uv run detect.py data/street_rgba.png` | 8件。透明な部分は黒く表示される |
| 縦向き写真の状態 | `uv run detect.py data/street_rotated.jpg` | 7件。出力画像は3000×2021の正しい向きで、枠の位置が物体と合う |

- エラーの場合は、`outputs/`に結果のファイルが作られない。

## 実装を変更したとき

```bash
uv run ruff check
uv run ruff format
```
