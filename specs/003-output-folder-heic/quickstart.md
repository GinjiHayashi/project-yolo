# Quickstart: 段階ごとの実行と確認

実装が1段階終わるごとに、対応する節を実行して確認する。引数と出力の詳細は
[contracts/cli.md](contracts/cli.md)、フォルダの構成は[data-model.md](data-model.md)を参照する。

## 準備

spec 001の準備が済み、`data/street.jpg`と`models/yolo26s.pt`があること。

変更の前後でCSVの内容が変わらないことを確かめるため、変更前の結果を控えておく(SC-106)。

```bash
uv run detect.py data/street.jpg
cp outputs/street_conf0.25_iou0.5_detections.csv /tmp/before.csv
```

変更前の形式の結果(`outputs/`直下のファイル)は、確認が終わったら手で削除してよい。

## US1: 結果を画像ごとのフォルダにまとめる

```bash
uv run detect.py data/street.jpg
uv run detect.py data/street.jpg --conf 0.5
ls outputs/street/
diff /tmp/before.csv outputs/street/street_conf0.25_iou0.5_detections.csv && echo 一致
```

**期待する結果**

- `outputs/street/`に、しきい値0.25と0.5の画像とCSVファイルが2組、計4つある。
- 画面に表示される保存先に、`outputs/street/`が含まれている。
- `diff`の結果が`一致`である(保存先だけが変わり、内容は変わらない)。

**エラーの確認**

```bash
# 存在しない画像: 終了コード1で、フォルダは作られない
uv run detect.py data/nothing.jpg; echo "終了コード: $?"
ls outputs/nothing  # 「そのようなファイルやディレクトリはありません」となる

# フォルダと同じ名前のファイルがある: 原因が表示され、終了コード1
mkdir -p outputs && touch outputs/blocked
cp data/street.jpg /tmp/blocked.jpg
uv run detect.py /tmp/blocked.jpg; echo "終了コード: $?"
rm outputs/blocked /tmp/blocked.jpg
```

## US2: iPhoneで撮ったHEIC画像をそのまま使う

準備として、依存を導入し直す。

```bash
uv sync
```

iPhoneで撮影した、人物が写っていない写真(HEIC形式)を`data/`にコピーする。横向きと縦向きの写真を
1枚ずつ用意する。以下では、ファイル名を`IMG_0001.HEIC`(横向き)、`IMG_0002.HEIC`(縦向き)とする。

```bash
uv run detect.py data/IMG_0001.HEIC
uv run detect.py data/IMG_0002.HEIC
```

**期待する結果**

- `outputs/IMG_0001/`と`outputs/IMG_0002/`に、画像とCSVファイルが保存される。
- 写っている主要な物体が正しいクラスで検出され、枠がその物体を囲んでいる(SC-102)。
- 縦向きの写真の結果の画像が、正しい向き(縦長)で、枠の位置もずれていない。
- 実行中に、ライブラリを追加でインストールする表示が出ない。

**JPEGとの比較(SC-103)**: 同じ写真をJPEGに変換し、検出結果を比べる。

```bash
uv run python -c '
import pi_heif
from PIL import Image
pi_heif.register_heif_opener()
Image.open("data/IMG_0001.HEIC").save("data/IMG_0001_conv.jpg", quality=95)
'
uv run detect.py data/IMG_0001_conv.jpg
```

両方のCSVで、物体の数とクラスが一致する。信頼度と座標は、変換による画質の差で多少ずれてよい。

**エラーの確認**

```bash
# 壊れたHEIC: 「画像として読み込めません」で終了コード1
printf 'broken' > /tmp/broken.heic
uv run detect.py /tmp/broken.heic; echo "終了コード: $?"

# .heif: 「対応していない形式です」で終了コード1
cp data/IMG_0001.HEIC /tmp/sample.heif
uv run detect.py /tmp/sample.heif; echo "終了コード: $?"
rm /tmp/broken.heic /tmp/sample.heif

uv run detect.py --help  # 対応形式にHEICが含まれている
```

**理解の確認**: HEICの写真で、向きの情報はどこで反映されているか。JPEGの場合と同じか。
