---

description: "画像1枚の物体検出のタスク一覧"
---

# Tasks: 画像1枚の物体検出

**Input**: Design documents from `/specs/001-image-object-detection/`

**Prerequisites**: [plan.md](plan.md)、[spec.md](spec.md)、[research.md](research.md)、
[data-model.md](data-model.md)、[contracts/cli.md](contracts/cli.md)、[quickstart.md](quickstart.md)

**Tests**: 自動テストのタスクは含めない。関数に分割する前のスクリプトは、利用者が実行して検証する
(憲章の原則IVとV)。分割する場合は、その時点で自動テストのタスクを追加する。

**Organization**: ストーリーごとにフェーズを分け、上から順に進める。

## Format: `[ID] [P?] [Story] Description`

- **[P]**: 並行して進められる(対象のファイルが異なり、未完了のタスクに依存しない)
- **[Story]**: 対応するユーザーストーリー(US1、US2、US3)
- **【利用者】**: 利用者本人が行うタスク。完了するまで次のフェーズに進まない

## Path Conventions

ファイルはすべてリポジトリの直下を基準に書く。コードは`detect.py`の1ファイルだけとし、`src/`や
`tests/`は作らない。

---

## Phase 1: Setup(環境の準備)

**Purpose**: 依存を導入し、ruffを使える状態にする

- [X] T001 `.gitignore`を作成し、`data/`、`models/`、`outputs/`、`.venv/`、`__pycache__/`、`.ruff_cache/`を除外する
- [X] T002 `pyproject.toml`と`.python-version`を作成し、Python 3.13、ultralytics 8.4.237、torch、torchvision、pillowと、開発用のruffを設定する。torchとtorchvisionは、PyTorch公式のCPU版の配布元から取得するよう指定する
- [X] T003 `uv sync`を実行して`uv.lock`を作成し、導入されたtorchがCPU版であることを確認する

---

## Phase 2: Foundational(画像とモデルの準備)

**Purpose**: すべてのストーリーで使う画像とモデルを用意する

**⚠️ CRITICAL**: このフェーズが終わるまで、ストーリーの実装を始めない

- [X] T004 `uv run yolo settings sync=False`を実行し、開発元と同期する設定が無効になったことを確認する(手順は`specs/001-image-object-detection/quickstart.md`の「準備」)
- [X] T005 同じ手順で`data/street.jpg`と`models/yolo26s.pt`を取得し、SHA-256の照合が両方とも`OK`になることを確認する
- [X] T006 `README.md`に、セットアップ手順(T003〜T005の内容)と、画像、モデル、ライブラリの出典とライセンスを書く。内容は`specs/001-image-object-detection/research.md`の1〜3と6に合わせる
- [X] T007 【利用者】`README.md`の手順と`pyproject.toml`の内容を確認する。確認後、`data/`と`models/`が差分に含まれないことを確かめてコミットする

**Checkpoint**: 依存、画像、モデルがそろい、実装を始められる

---

## Phase 3: User Story 1 - 検出結果を画像で確認する (Priority: P1) 🎯 MVP

**Goal**: 画像を1枚指定して実行すると、枠、クラス名、信頼度を描いた画像が保存される

**Independent Test**: `uv run detect.py data/street.jpg`を実行し、`outputs/street_detected.png`を見て
確認する

### Implementation for User Story 1

- [X] T008 [US1] `detect.py`を作成し、画像のパスを引数で受け取り、検出の前に入力を確認する処理を書く。`data-model.md`の`入力画像.パス`と`入力画像.形式`の検証に従い、画像として最後まで読み込めるかはPillowで確かめる。モデルのファイルの有無も確認する。エラーの表示と終了コードは`contracts/cli.md`に従う
- [X] T009 [US1] `detect.py`に、`models/yolo26s.pt`を使ってCPUで検出する処理を追加する。入力サイズとしきい値は、`data-model.md`の`実行条件.入力サイズ`、`実行条件.信頼度のしきい値`、`実行条件.重なり(IoU)のしきい値`の既定値を明示して渡し、それぞれの意味をコメントに書く
- [X] T010 [US1] `detect.py`に、検出結果を描いた画像を`outputs/<名前>_detected.png`に保存し、`contracts/cli.md`の「画面の表示」にある項目を表示する処理を追加する
- [X] T011 [US1] `detect.py`に`uv run ruff check`と`uv run ruff format`を実行し、指摘を解消する。`quickstart.md`のUS1の手順を実行し、期待する結果と比べる
- [X] T012 [US1] `README.md`に、画像を検出する実行方法と出力ファイルの説明を追加する
- [X] T013 [US1] 【利用者】コードの説明、実行方法、確認点の提示を受け、`detect.py`を読んで`quickstart.md`のUS1(理解の確認とエラーの確認を含む)を行う。確認後にコミットする

**Checkpoint**: 画像での検出が単独で動き、利用者の確認が済んでいる

---

## Phase 4: User Story 2 - 検出結果を数値で残す (Priority: P2)

**Goal**: 検出結果が、項目ごとに列を分けたCSVファイルにも保存される

**Independent Test**: `uv run detect.py data/street.jpg`を実行し、`outputs/street_detections.csv`と
描画された画像を見比べて確認する

### Implementation for User Story 2

- [X] T014 [US2] `detect.py`に、検出結果を`outputs/<名前>_detections.csv`に保存する処理を追加する。列は`data-model.md`の`検出結果.class_id`、`検出結果.class_name`、`検出結果.confidence`、`検出結果.x_min`、`検出結果.y_min`、`検出結果.x_max`、`検出結果.y_max`とし、並び順、桁数、0件の場合の扱いは`contracts/cli.md`の「CSVファイル」に従う
- [X] T015 [US2] `detect.py`に`uv run ruff check`と`uv run ruff format`を実行し、指摘を解消する。`quickstart.md`のUS2の手順を実行し、2回の実行でCSVの内容が一致することも確認する
- [X] T016 [US2] `README.md`に、CSVファイルの列の説明を追加する
- [X] T017 [US2] 【利用者】US1からの変更点の説明、実行方法、確認点の提示を受け、`detect.py`の変更を読んで`quickstart.md`のUS2(理解の確認を含む)を行う。確認後にコミットする

**Checkpoint**: 画像と数値の両方で結果が残り、利用者の確認が済んでいる

---

## Phase 5: User Story 3 - しきい値を変えて結果を比べる (Priority: P3)

**Goal**: 信頼度と重なりのしきい値を、実行時に変えられる

**Independent Test**: `--conf`と`--iou`の値を変えて実行し、検出数と画像の違いを確認する

### Implementation for User Story 3

- [X] T018 [US3] `detect.py`に`--conf`と`--iou`の引数を追加し、検出に渡す。既定値と範囲は、`data-model.md`の`実行条件.信頼度のしきい値`と`実行条件.重なり(IoU)のしきい値`に従う。範囲外の値の場合は、指定できる範囲を表示し、検出を行わずに終了コード2で終了する
- [X] T019 [US3] `detect.py`に`uv run ruff check`と`uv run ruff format`を実行し、指摘を解消する。`quickstart.md`のUS3の手順を実行し、検出数を期待する結果と比べる
- [X] T020 [US3] `README.md`に、`--conf`と`--iou`の使い方と既定値を追加する
- [X] T021 [US3] 【利用者】US2からの変更点の説明、実行方法、確認点の提示を受け、`detect.py`の変更を読んで`quickstart.md`のUS3(理解の確認を含む)を行う。確認後にコミットする

**Checkpoint**: すべてのストーリーが動き、利用者の確認が済んでいる

---

## Phase 6: 仕上げと見直し

**Purpose**: 例外時の動作を確かめ、今後の構成を判断する

- [X] T022 `data/street.jpg`を加工して、白黒、透過PNG、撮影時の向きの情報を持つ縦向き、壊れたJPEGの4枚を`data/`に作る。加工は1回限りのコマンドで行い、そのコマンドを`specs/001-image-object-detection/quickstart.md`の「例外の確認」に追加する
- [X] T023 `specs/001-image-object-detection/quickstart.md`の「例外の確認」をすべて実行し、期待と異なる動作があれば`detect.py`を直す。エラーの場合に、`outputs/`に結果のファイルが作られないことも確認する
- [X] T024 リポジトリを一時フォルダにクローンし、`README.md`の手順だけで検出結果を得られることと、処理が30秒以内に終わることを確認する
- [X] T025 `uv run ruff check`と`uv run ruff format --check`が成功し、データ、モデル、出力がgitの管理対象に含まれていないことを確認する
- [X] T026 【利用者】T022〜T025の結果を確認し、`detect.py`を関数に分割するかを`plan.md`の「見直し」に沿って判断する。分割する場合は、自動テストを含むタスクをこのファイルに追加する。確認後にコミットする

---

## Phase 7: 出力名の変更

**Purpose**: しきい値を変えた結果を上書きせず、見比べられるようにする(FR-013)

- [X] T027 `detect.py`で、結果のファイル名を`contracts/cli.md`の「出力ファイル」に従って`<名前>_conf<CONF>_iou<IOU>_detected.png`と`<名前>_conf<CONF>_iou<IOU>_detections.csv`にする。名前の決め方をコメントに書く
- [X] T028 `detect.py`に`uv run ruff check`と`uv run ruff format`を実行し、指摘を解消する。`quickstart.md`のUS3の手順を実行し、しきい値ごとに別のファイルが残ること、`--conf 0.250`が`--conf 0.25`と同じファイルを上書きすること、既定値の結果のCSVが変更前と一致することを確認する
- [X] T029 `README.md`の出力ファイルの説明を新しい名前に直す
- [X] T030 【利用者】変更点の説明、実行方法、確認点の提示を受け、`detect.py`の変更を読んで確認する。確認後にコミットする

---

## Dependencies & Execution Order

### Phase Dependencies

```text
Phase 1 → Phase 2 → US1 → US2 → US3 → Phase 6 → Phase 7
```

- 各フェーズは、前のフェーズの【利用者】のタスクが終わってから始める。
- US2とUS3は、どちらも`detect.py`に処理を足すので、US1の完成を前提とする。

### Within Each User Story

実装、リントとフォーマットと動作確認、READMEの更新、利用者の確認とコミットの順に進める。

### Parallel Opportunities

並行して進めるタスク([P])は設けない。実装の対象が`detect.py`の1ファイルで、1段階ずつ理解しながら
進めることを優先するためである。

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Phase 1とPhase 2で、環境、画像、モデルを用意する。
2. Phase 3で、検出結果を画像で確認できるようにする。
3. **ここで止まり、利用者が確認する**(T013)。

### Incremental Delivery

1. US1: 検出結果が画像で得られる(MVP)
2. US2: 検出結果が数値でも残る
3. US3: しきい値を変えて比べられる
4. 仕上げ: 例外時の動作を確かめ、分割の要否を判断する

---

## Notes

- 1回の`/speckit-implement`では、次の【利用者】のタスクの手前まで進めて止まる。
- 完了したタスクは`[x]`に変える。
- 期待する検出数は、ライブラリの版や計算環境によってわずかに変わることがある。異なる場合は、原因を
  確かめてから`quickstart.md`を直す。
