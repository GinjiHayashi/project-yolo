# project-yolo

YOLOによる物体認識の練習用リポジトリ

画像1枚から物体を検出し、枠を描いた画像と数値(CSV)を保存するスクリプトを、段階的に実装している。
現在は、枠を描いた画像の保存までできる。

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

リポジトリの直下で、画像のパス(JPEGまたはPNG)を指定して実行する。

```bash
uv run detect.py data/street.jpg
```

検出した物体の枠、クラス名、信頼度を描いた画像が、`outputs/street_detected.png`に保存される。

- 出力先の名前は、入力ファイル名から拡張子を除き、`_detected.png`を付けたもの。同じ名前のファイルは
  上書きする。
- 検出できるのは、人、車、犬など80種類の物体である。誤検出や見落としが起こることもある。
- 使用したモデルとしきい値は、実行時に画面に表示する。

## 出典とライセンス

画像、モデル、ライブラリは、このリポジトリに含めていない。

| 対象 | 出典 | ライセンス |
|---|---|---|
| 動作確認用の画像 `data/street.jpg` | [Wikimedia Commons(NARA 556707)](https://commons.wikimedia.org/wiki/File:BUS_STRIKE_IN_WASHINGTON,_DISTRICT_OF_COLUMBIA,_DURING_MAY_1974,_RESULTED_IN_250,000_PEOPLE_HAVING_TO_FIND_ALTERNATE..._-_NARA_-_556707.jpg)、撮影: Jim Pickerell、所蔵: 米国国立公文書館 | パブリックドメイン |
| 学習済みモデル YOLO26s `models/yolo26s.pt` | [Ultralytics assets v8.4.0](https://github.com/ultralytics/assets/releases/tag/v8.4.0) | AGPL-3.0 |
| ライブラリ `ultralytics` 8.4.237 | [ultralytics/ultralytics](https://github.com/ultralytics/ultralytics) | AGPL-3.0 |

AGPL-3.0は、プログラムを配布したり、ネットワーク経由で提供したりする場合に、ソースコードの開示などを
求める。公開、配布、商用利用をする場合は、その前に条件を確認する。

## 開発

コードを変更した後は、リントとフォーマットを実行する。

```bash
uv run ruff check
uv run ruff format
```

仕様と計画は[specs/001-image-object-detection/](specs/001-image-object-detection/)、開発の原則は
[憲章](.specify/memory/constitution.md)にある。
