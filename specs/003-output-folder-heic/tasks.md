---

description: "画像ごとの保存先フォルダとHEIC形式への対応のタスク一覧"
---

# Tasks: 画像ごとの保存先フォルダとHEIC形式への対応

**Input**: Design documents from `/specs/003-output-folder-heic/`

**Prerequisites**: [plan.md](plan.md)、[spec.md](spec.md)、[research.md](research.md)、
[data-model.md](data-model.md)、[contracts/cli.md](contracts/cli.md)、[quickstart.md](quickstart.md)

**Tests**: 自動テストのタスクは含めない。`detect.py`は関数に分割していないため、利用者が実行して検証する
(憲章の原則IVとV)。

**Organization**: ストーリーごとにフェーズを分け、上から順に進める。

## Format: `[ID] [P?] [Story] Description`

- **[P]**: 並行して進められる(対象のファイルが異なり、未完了のタスクに依存しない)
- **[Story]**: 対応するユーザーストーリー(US1、US2)
- **【利用者】**: 利用者本人が行うタスク。完了するまで次のフェーズに進まない

## Path Conventions

ファイルはすべてリポジトリの直下を基準に書く。コードは`detect.py`の1ファイルのままとし、`src/`や
`tests/`は作らない。

---

## Phase 1: Setup(変更前の結果を控える)

**Purpose**: 変更の前後でCSVの内容が変わらないことを確かめられるようにする(SC-106)

- [X] T001 変更前の`detect.py`で`quickstart.md`の「準備」を実行し、`outputs/street_conf0.25_iou0.5_detections.csv`を`/tmp/before.csv`に控える

**Checkpoint**: 比較用のCSVがそろい、実装を始められる

---

## Phase 2: User Story 1 - 結果を画像ごとのフォルダにまとめる (Priority: P1) 🎯 MVP

**Goal**: 結果の画像とCSVファイルが`outputs/<画像名>/`に保存される

**Independent Test**: `quickstart.md`のUS1を実行し、`outputs/street/`の中身と、変更前とのCSVの一致を
確認する

### Implementation for User Story 1

- [X] T002 [US1] `detect.py`の「3. 結果の出力」で、保存先のフォルダを`data-model.md`の`結果のフォルダ.場所`(`入力画像.画像名`から決める)にし、`結果のフォルダ.作る時期`に従って`outputs/`ごと作る。ファイル名は`結果のフォルダ.中身`のとおり変えない。フォルダを作れない場合は、`contracts/cli.md`の「終了コードとエラー」に従い原因を表示して終了コード1で終了する。保存先をフォルダ単位にする理由をコメントに書く
- [X] T003 [US1] `detect.py`に`uv run ruff check`と`uv run ruff format`を実行し、指摘を解消する。`quickstart.md`のUS1の手順(エラーの確認を含む)を実行し、期待する結果と比べる
- [X] T004 [US1] `README.md`の「使い方」の出力ファイルの説明を`outputs/<画像名>/`の構成に直し、拡張子だけが異なる同名画像は同じファイルに上書きされることを書く。「開発」の仕様の参照先に`specs/003-output-folder-heic/`を加える
- [X] T005 [US1] 【利用者】変更点の説明、実行方法、確認点の提示を受け、`detect.py`の変更を読んで`quickstart.md`のUS1を行う。確認後にコミットする

**Checkpoint**: 画像ごとのフォルダへの保存が動き、利用者の確認が済んでいる

---

## Phase 3: User Story 2 - iPhoneで撮ったHEIC画像をそのまま使う (Priority: P2)

**Goal**: HEIC形式の写真を変換せずに指定して、JPEGと同じ形式の結果を得られる

**Independent Test**: `quickstart.md`のUS2を実行し、利用者のiPhoneの写真(横向きと縦向き)で結果を確認
する

### Implementation for User Story 2

- [X] T006 [US2] `pyproject.toml`の`dependencies`に`pi-heif`を、用途のコメント付きで追加し、`uv sync`で`uv.lock`を更新する。導入された版が1.4.0であることを確認する(版が異なる場合は`research.md`の事前検証をやり直す)
- [X] T007 [US2] `detect.py`の「1. 入力の確認」で、本来のPillowの`Image.open`で読み込みを確認する前に`pi_heif.register_heif_opener()`を呼ぶ。自動インストールを止めているため自分で登録する理由を、`research.md`の1に沿ってコメントに書く
- [X] T008 [US2] `detect.py`の対応する拡張子を`data-model.md`の`入力画像.形式`に合わせて`.heic`を加え(`.heif`は加えない)、`contracts/cli.md`の「実行形式」に従って`--help`と対応していない形式のエラーメッセージにHEICを含める
- [X] T009 [US2] `detect.py`に`uv run ruff check`と`uv run ruff format`を実行し、指摘を解消する。`research.md`の末尾の方法で見本のHEICを一時フォルダに作り、検出結果が8件で`data/street.jpg`と一致することと、`quickstart.md`のUS2の「エラーの確認」を実行して期待どおりであることを確認する
- [X] T010 [US2] `README.md`の「使い方」で対応形式にHEICを加え、「出典とライセンス」の表に`pi-heif` 1.4.0(ソースはBSD-3-Clause、バイナリは同梱ライブラリによりLGPLv3)を`research.md`の1に沿って追加する
- [X] T011 [US2] 【利用者】変更点の説明、実行方法、確認点の提示を受け、`detect.py`と`pyproject.toml`の変更を読んで、自分のiPhoneの写真で`quickstart.md`のUS2(JPEGとの比較、理解の確認を含む)を行う。写真がコミットに含まれないことを確かめてからコミットする

**Checkpoint**: HEICの写真で検出でき、利用者の確認が済んでいる

---

## Phase 4: 仕上げ

**Purpose**: 新しい環境での再現と、マージ前の確認を行う

- [ ] T012 リポジトリを一時フォルダにクローンし、`README.md`の手順だけで、追加のインストールなしにHEICの見本から検出結果を得られることと、処理が30秒以内に終わることを確認する(SC-104、SC-105)
- [ ] T013 `uv run ruff check`と`uv run ruff format --check`が成功し、データ、モデル、出力、利用者の写真がgitの管理対象に含まれていないことを確認する
- [ ] T014 【利用者】T012とT013の結果を確認し、`main`へのマージに進むかを判断する

---

## Dependencies & Execution Order

### Phase Dependencies

```text
Phase 1 → US1 → US2 → Phase 4
```

- 各フェーズは、前のフェーズの【利用者】のタスクが終わってから始める。
- US2の結果も画像名のフォルダに保存されるため、US1の完成を前提とする。
- T001は、US1の変更を始める前に行う。変更後は変更前の結果を作れない。

### Within Each User Story

依存の追加(US2のみ)、実装、リントとフォーマットと動作確認、READMEの更新、利用者の確認とコミットの順に
進める。

### Parallel Opportunities

並行して進めるタスク([P])は設けない。実装の対象が`detect.py`の1ファイルで、1段階ずつ理解しながら
進めることを優先するためである。

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Phase 1で、変更前のCSVを控える。
2. Phase 2で、結果を画像ごとのフォルダに保存するようにする。
3. **ここで止まり、利用者が確認する**(T005)。

### Incremental Delivery

1. US1: 結果が画像ごとのフォルダにまとまる(MVP)
2. US2: iPhoneのHEICの写真をそのまま使える
3. 仕上げ: 新しい環境で再現でき、マージの準備が整う

---

## Notes

- 1回の`/speckit-implement`では、次の【利用者】のタスクの手前まで進めて止まる。
- 完了したタスクは`[x]`に変える。
- 変更前の形式で`outputs/`直下に残った結果は、利用者が必要に応じて手で削除する。
