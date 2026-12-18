# Implementation Plan: 画像ごとの保存先フォルダとHEIC形式への対応

**Branch**: `feature/add_heic` | **Date**: 2026-12-18 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/003-output-folder-heic/spec.md`

## Summary

spec 001で作った`detect.py`に、2つの変更を順に加える。

1. 結果の保存先を`outputs/<画像名>/`に変える。ファイル名は変えない。
2. HEIC形式の画像を入力に使えるようにする。`pi-heif`を依存に追加して`uv.lock`で固定し、`detect.py`で
   PillowにHEICの読み込みを登録する。

検出の処理、画面の表示の項目、CSVの形式は変えない。

## Technical Context

**Language/Version**: Python 3.13

**Primary Dependencies**: ultralytics 8.4.237、torchとtorchvision(CPU版)、pillow。US2で`pi-heif`
(1.4.0)を追加する。開発用にruff。正確な版は`uv.lock`で固定する

**Storage**: ローカルファイルのみ(入力は`data/`、モデルは`models/`、結果は`outputs/<画像名>/`)

**Testing**: 関数に分割していないスクリプトのため、利用者が実行して検証する(憲章の原則IV)

**Target Platform**: Linux(WSL2を含む)、CPUのみ

**Project Type**: 1ファイルのコマンドラインスクリプト

**Performance Goals**: CPUで画像1枚を30秒以内に処理する(事前検証では、HEIC 1枚の検出に約0.4秒)

**Constraints**: GPUを使わない。実行中にライブラリを自動でインストールしない(`YOLO_AUTOINSTALL=false`
を維持する)

**Scale/Scope**: 利用者1人、1回の実行につき画像1枚。変更は`detect.py`の十数行と、依存1つの追加

未確定の項目はない。選定の根拠と事前検証の結果は[research.md](research.md)に記載する。

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

憲章v1.2.0に対して確認した。

| 原則 | 設計での対応 | 設計前 | 設計後 |
|---|---|---|---|
| I. シンプルさと学習優先 | HEICの読み込みは自作せず`pi-heif`に任せる。追加する依存は、今回の要件(HEICの入力)に必要な1つだけで、`.heif`など使う予定のない形式は足さない。入力、検出、出力の区切りは変えない | 適合 | 適合 |
| II. 再現性 | `pi-heif`を`pyproject.toml`に加え、`uv.lock`で版を固定する。自動インストールの無効化を維持し、実行中に環境が変わらないようにする。READMEの手順だけでHEICを処理できるようにする | 適合 | 適合 |
| III. データ・成果物の管理 | 結果は引き続き`outputs/`の下で、gitの管理対象外。利用者のiPhoneの写真はコミットしない。`pi-heif`のライセンス(LGPLv3のバイナリ)をREADMEに記録する | 適合 | 適合 |
| IV. ロジックのテスト | 関数に分割していないため、自動テストは必須ではない。quickstartの手順で、利用者が実行して検証する | 適合 | 適合 |
| V. 段階的な実装と検証 | 保存先の変更(US1)とHEIC対応(US2)を別々に実装し、それぞれ利用者の検証が終わってから次へ進む。関数への分割は行わない | 適合 | 適合 |
| 範囲と技術的制約 | Python、uv、ruffを使い、CPUだけで動かす。学習の機能や依存は含めない | 適合 | 適合 |

違反はない。

## Project Structure

### Documentation (this feature)

```text
specs/003-output-folder-heic/
├── spec.md
├── plan.md              # このファイル
├── research.md          # 技術選定の根拠と事前検証の結果
├── data-model.md        # 入力画像と結果のフォルダ
├── quickstart.md        # 段階ごとの実行方法と確認点
├── contracts/
│   └── cli.md           # spec 001の仕様からの変更点
├── checklists/
│   └── requirements.md
└── tasks.md             # /speckit-tasksで作成する
```

### Source Code (repository root)

```text
project-yolo/
├── detect.py            # US1: 保存先の変更、US2: HEICの登録と拡張子の追加
├── pyproject.toml       # US2: pi-heifを追加
├── uv.lock              # US2: 更新
├── README.md            # US1: 保存先の説明、US2: HEICの説明とライセンス
└── outputs/
    └── <画像名>/        # US1で追加(git対象外)
```

**Structure Decision**: spec 001と同じく、`detect.py`の1ファイルのまま変更する。保存先とHEICの処理は
どちらも数行で、関数に分けるほどの重複や複雑さは生じない。

## 実装の進め方

| 区切り | 変更する内容 | 利用者が確認すること |
|---|---|---|
| US1 保存先 | `detect.py`の「3. 結果の出力」で、保存先を`outputs/<画像名>/`にし、作れない場合のエラーを足す。README(保存先、仕様の参照先)を更新する | 画像ごとのフォルダに結果がまとまり、CSVの内容は変わらないか |
| US2 HEIC | `pi-heif`を依存に追加する。`detect.py`の「1. 入力の確認」で、HEICの読み込みを登録し、対応する拡張子に`.heic`を足す。README(使い方、ライセンス)を更新する | iPhoneの写真が正しい向きで検出され、JPEGと結果が一致するか |

各区切りでは、実装、ruffによるリントとフォーマット、実行方法と確認点の提示、利用者の検証、コミットの
順に進める。

**US1の要点**

- フォルダは、検出が終わって結果を保存する直前に作る。エラーで終了した場合に、空のフォルダが残らない
  ようにするため。
- フォルダを作れない場合(同じ名前のファイルがあるなど)は、`sys.exit`で原因を表示し、終了コード1で
  終了する。

**US2の要点**

- `pi-heif`の登録は、本来のPillowの`Image.open`を使った読み込みの確認より前に行う。登録しないと、
  HEICは「画像として読み込めません」になる。
- 登録する理由(`ultralytics`の自動インストールを止めているため、自分で登録する)をコメントに書く。
- 壊れたHEICは、今の確認処理(`OSError`の捕捉)でエラーにできるので、変更しない。

**ドキュメントの更新**

- README: 保存先のフォルダ構成、拡張子だけが異なる同名画像は上書きされること、HEICの使い方、
  `pi-heif`の出典とライセンス、仕様の参照先にspec 003を追加する。
- spec 001の`contracts/cli.md`などは、作成時点の記録として変更しない。最新の仕様は、spec 003の
  [contracts/cli.md](contracts/cli.md)と合わせて読む。

## Complexity Tracking

憲章への違反がないため、記載事項はない。
