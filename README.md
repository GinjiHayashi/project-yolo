# project-yolo

YOLOによる物体認識の練習用リポジトリ

画像1枚から物体を検出し、枠を描いた画像と数値(CSV)を保存するスクリプトを、段階的に実装している。
検出のしきい値は、実行時に変更できる。

## 必要なもの

- Linux(WSL2を含む)。GPUは不要
- [uv](https://docs.astral.sh/uv/)、curl
- 初回のインターネット接続と、約2GBの空き容量

Python 3.13は、なければuvが自動で導入する。

## セットアップ

リポジトリの直下で、上から順に実行する。

### 1. ライブラリを導入する

```bash
uv sync
```

### 2. 開発元との同期を無効にする

`ultralytics`は、初期状態で利用状況などを開発元と同期する。この設定はPCのユーザー単位で保存される
ため、他のプロジェクトで使う`ultralytics`にも影響する。

```bash
uv run yolo settings sync=False
```

### 3. 画像とモデルを取得する

```bash
mkdir -p data models

curl -fL -A "generic-client/1.0" -o data/street.jpg \
  "https://upload.wikimedia.org/wikipedia/commons/c/c9/BUS_STRIKE_IN_WASHINGTON%2C_DISTRICT_OF_COLUMBIA%2C_DURING_MAY_1974%2C_RESULTED_IN_250%2C000_PEOPLE_HAVING_TO_FIND_ALTERNATE..._-_NARA_-_556707.jpg"

curl -fL -o models/yolo26s.pt \
  https://github.com/ultralytics/assets/releases/download/v8.4.0/yolo26s.pt
```

### 4. 取得したファイルを確認する

```bash
sha256sum -c <<'SUMS'
577f7ad8f1dcbd30f887ff801b65b61495b4b1b09b938ceb07b63439b7899cc7  data/street.jpg
646f8bc3fe0a656803d95c294f7852321748cb29d13466a1af8862e2db384a1b  models/yolo26s.pt
SUMS
```

どちらも`OK`と表示されれば、準備は完了である。

## 使い方

リポジトリの直下で、画像のパスを指定して実行する。対応する形式は、JPEG(`.jpg`、`.jpeg`)、PNG(`.png`)、
HEIC(`.heic`)で、拡張子の大文字と小文字は区別しない。

```bash
uv run detect.py data/street.jpg
```

iPhoneで撮影したHEIC形式の写真も、変換せずにそのまま指定できる。縦向きに撮影した写真は、正しい向きに
直してから検出する。

```bash
uv run detect.py data/IMG_0001.HEIC
```

`outputs/street/`に、次の2つのファイルが保存される。

| ファイル | 内容 |
|---|---|
| `street_conf0.25_iou0.5_detected.png` | 検出した物体の枠、クラス名、信頼度を描いた画像 |
| `street_conf0.25_iou0.5_detections.csv` | 検出結果の数値。物体ごとに1行で、信頼度の高い順に並ぶ |

フォルダ名とファイル名の`street`の部分は、入力ファイル名から拡張子を除いたものになる。結果は画像ごとの
フォルダにまとまる。`conf`と`iou`の後ろには、使用したしきい値(後述)が入る。しきい値を変えて実行すると
同じフォルダに別のファイルとして保存されるので、結果を見比べられる。

```text
outputs/
└── street/
    ├── street_conf0.25_iou0.5_detected.png
    ├── street_conf0.25_iou0.5_detections.csv
    ├── street_conf0.5_iou0.5_detected.png
    └── street_conf0.5_iou0.5_detections.csv
```

同じ画像と同じしきい値で実行した場合は、以前のファイルを上書きする。拡張子だけが異なる画像
(`street.jpg`と`street.heic`など)も、同じファイルに上書きされる。

CSVの列は次のとおり。物体が1つも検出されなかった場合は、見出し行だけになる。

| 列 | 内容 |
|---|---|
| `class_id` | クラス番号(0〜79) |
| `class_name` | クラス名(例: `car`) |
| `confidence` | 信頼度(0〜1)。その物体である確からしさ |
| `x_min`、`y_min` | 枠の左上の座標(ピクセル) |
| `x_max`、`y_max` | 枠の右下の座標(ピクセル) |

座標は、元画像の左上を原点とし、右と下に向かって大きくなる。

### しきい値を変える

2つのしきい値を、0〜1の範囲で指定できる。使用した値は、実行時に画面に表示される。

```bash
uv run detect.py data/street.jpg --conf 0.5
uv run detect.py data/street.jpg --iou 0.1
```

| 引数 | 既定値 | 意味 | 値を上げると |
|---|---|---|---|
| `--conf` | 0.25 | 信頼度のしきい値。これより信頼度が低い検出を捨てる | 誤検出が減り、見落としが増える |
| `--iou` | 0.5 | 重なりのしきい値。同じクラスの枠がこれを超えて重なる場合は、信頼度が最も高い枠だけを残す | 同じ物体に枠が重複して残りやすくなる |

既定値は、`ultralytics`の既定値と同じである。用途に合わせて最適化した値ではない。

- 検出できるのは、人、車、犬など80種類の物体である。誤検出や見落としが起こることもある。
- 使用したモデルとしきい値は、実行時に画面に表示する。

## 出典とライセンス

画像、モデル、ライブラリは、このリポジトリに含めていない。

| 対象 | 出典 | ライセンス |
|---|---|---|
| 動作確認用の画像 `data/street.jpg` | [Wikimedia Commons(NARA 556707)](https://commons.wikimedia.org/wiki/File:BUS_STRIKE_IN_WASHINGTON,_DISTRICT_OF_COLUMBIA,_DURING_MAY_1974,_RESULTED_IN_250,000_PEOPLE_HAVING_TO_FIND_ALTERNATE..._-_NARA_-_556707.jpg)、撮影: Jim Pickerell、所蔵: 米国国立公文書館 | パブリックドメイン |
| 学習済みモデル YOLO26s `models/yolo26s.pt` | [Ultralytics assets v8.4.0](https://github.com/ultralytics/assets/releases/tag/v8.4.0) | AGPL-3.0 |
| ライブラリ `ultralytics` 8.4.237 | [ultralytics/ultralytics](https://github.com/ultralytics/ultralytics) | AGPL-3.0 |
| ライブラリ `pi-heif` 1.4.0(HEIC形式の読み込み) | [bigcat88/pillow_heif](https://github.com/bigcat88/pillow_heif) | ソースはBSD-3-Clause。配布されるバイナリは、同梱する`libheif`と`libde265`によりLGPLv3 |

AGPL-3.0は、プログラムを配布したり、ネットワーク経由で提供したりする場合に、ソースコードの開示などを
求める。公開、配布、商用利用をする場合は、その前に条件を確認する。LGPLv3のライブラリを含めて配布する
場合も、同じく条件を確認する。

## 開発

コードを変更した後は、リントとフォーマットを実行する。

```bash
uv run ruff check
uv run ruff format
```

仕様と計画は[specs/001-image-object-detection/](specs/001-image-object-detection/)にある。保存先の
フォルダとHEIC形式への対応による変更点は、[specs/003-output-folder-heic/](specs/003-output-folder-heic/)に
ある。開発の原則は[憲章](.specify/memory/constitution.md)にある。
