# Research: 画像ごとの保存先フォルダとHEIC形式への対応

**Date**: 2026-12-18

技術選定の結果と理由をまとめる。HEIC形式の読み込みは、プロジェクトの環境を変えずに`pi-heif`を一時的に
追加して、実際に動かして確かめた。見本のHEICは、`data/street.jpg`から作った(作り方は末尾に記載)。

## 1. HEIC形式の読み込み

**Decision**: `pi-heif` 1.4.0を依存に追加し、`detect.py`の入力の確認の前に`register_heif_opener()`を
呼んで、PillowでHEICを読めるようにする。

**Rationale**:

- `ultralytics` 8.4.237は、HEICを画像の形式として受け付ける。読み込みは`pi-heif`に任せ、必要になった
  時点で自動でインストールする作りになっている(`ultralytics/utils/patches.py`の`image_open`)。
- 本プロジェクトでは`YOLO_AUTOINSTALL=false`で自動インストールを止めている。`uv.lock`で固定した
  環境を保つための設定であり、外さない。そのため`pi-heif`を明示的に依存へ加え、`uv.lock`で固定する。
- `detect.py`は、壊れた画像の確認に、`ultralytics`が置き換える前のPillowの`Image.open`を使っている。
  これはHEICを読めないため、`detect.py`自身で`register_heif_opener()`を呼ぶ必要がある。登録はPillow
  全体に効くので、`ultralytics`側の読み込みも同じ仕組みで動く。
- `ultralytics`が想定しているライブラリと同じものを使うため、読み込み方が食い違わない。

**事前検証の結果**:

| 確認したこと | 結果 |
|---|---|
| 登録前に、本来の`Image.open`でHEICを開く | `UnidentifiedImageError`(読めない) |
| 登録後に、本来の`Image.open`でHEICを開く | 読める。大きさは3000×2021 |
| JPEGから変換したHEICと、元のJPEGで検出する | どちらも8件(車6、消火栓1、一時停止の標識1) |
| 向きの情報(90度回転)を持つHEICとJPEGで検出する | どちらも正しい向き(縦3000×横2021)に直され、検出結果も一致 |
| 拡張子が大文字の`.HEIC` | 小文字と同じく処理される |
| 中身が壊れた`.heic` | `UnidentifiedImageError`。`OSError`の一種なので、今の確認処理でエラーにできる |
| HEIC 1枚の検出にかかる時間(モデル読み込み後) | 約0.4秒 |

**Alternatives considered**:

- `pillow-heif`: 同じ作者による、書き出しにも対応した版。読み込みだけなら`pi-heif`で足り、配布物も
  大きい(Linux用で約5.5MiB、`pi-heif`は約1.4MiB)。`ultralytics`も`pi-heif`を前提にしている。
- HEICをJPEGに変換してから実行する: 追加の依存はいらないが、利用者の手間が残り、「HEICをそのまま
  使う」という要件を満たさない。
- `YOLO_AUTOINSTALL`を有効にして`ultralytics`に任せる: 実行中に環境が変わり、憲章の原則II(再現性)に
  反する。`detect.py`の入力の確認でもHEICを読めない。

**ライセンス**:

- `pi-heif`のソースコードはBSD-3-Clauseである。
- 配布されるバイナリ(wheel)は、同梱する`libheif`と`libde265`がLGPLv3のため、全体としてLGPLv3になる
  (wheelに含まれる`LICENSES_bundled.txt`による)。
- 個人の練習用に、ライブラリとしてそのまま使う範囲では問題ない。READMEの出典とライセンスの表に記載する。

**注意点**:

- `pi-heif`は撮影時の向きの情報を読み込み時に反映し、向きの情報を「回転なし」に書き換える。
  `ultralytics`もこの画像を使うため、枠とCSVの座標は正しい向きの画像が基準になる。JPEGの場合と同じ
  である。
- iPhoneで撮影した実際の写真は、向きの情報を画像の中の別の場所(HEIC固有の回転情報)に持つことがある。
  事前検証の見本では確かめていないため、実装後に利用者の写真で確認する(quickstartのUS2)。
- 一部の`.heif`ファイルもこの仕組みで読めるが、specの決定に従い、拡張子の確認で対象外にする。

## 2. 結果の保存先フォルダ

**Decision**: 保存先を`outputs/<画像名>/`とし、ファイル名は変更前と同じ
`<画像名>_conf<CONF>_iou<IOU>_detected.png`と`..._detections.csv`にする。フォルダは、検出が終わって
結果を保存する直前に作る。

**Rationale**:

- 変更前と同じく、検出の後でフォルダを作るので、エラーで終了した場合はフォルダもファイルも残らない
  (FR-104)。
- ファイル名を変えないので、しきい値を含めて上書きを防ぐ仕組み(spec 001のFR-013)をそのまま使える。
- `outputs/`がない場合も、親のフォルダごと作れば1回の処理で済む。

**作れない場合の扱い**:

- `outputs/street`という名前のファイルが既にあると、フォルダを作れずにエラーになる(`FileExistsError`)。
  原因を表示し、終了コード1で終了する。
- このときは検出が終わった後になるが、結果のファイルは作らないので、FR-104を満たす。検出の前に確認する
  方法もあるが、まれな状況のために入力の確認を増やすより、保存時の1か所で扱うほうが流れを追いやすい。

**Alternatives considered**:

- フォルダ名に拡張子を含める(`outputs/street_heic/`): 拡張子だけが異なる同名画像の上書きは防げるが、
  specで上書きを許容すると決めたため採用しない。

## 見本のHEICの作り方(事前検証用)

プロジェクトの環境を変えずに、書き出しに対応した`pillow-heif`を一時的に使った。

```bash
uv run --no-project --with pillow-heif --python 3.13 python -c '
from PIL import Image
import pillow_heif
pillow_heif.register_heif_opener()
Image.open("data/street.jpg").save("street.heic", quality=90)
'
```

実装後の確認には、利用者がiPhoneで撮影した写真を使う。
