# Implementation Plan: 画像1枚の物体検出

**Branch**: `feature/create_yolo_practice` | **Date**: 2026-12-14 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/001-image-object-detection/spec.md`

## Summary

画像1枚を入力し、学習済みモデルYOLO26sで物体を検出して、枠を描いた画像とCSVファイルを保存する。

前処理から後処理までは`ultralytics`に任せる。1つのスクリプト`detect.py`に、検出と画像の保存、CSVの
保存、しきい値の変更の順で機能を足し、1つ足すごとに利用者がコードと動作を確認する。

## Technical Context

**Language/Version**: Python 3.13

**Primary Dependencies**: ultralytics 8.4.237、torchとtorchvision(CPU版)、pillow。開発用にruff。
正確な版は`uv.lock`で固定する

**Storage**: ローカルファイルのみ(入力は`data/`、モデルは`models/`、結果は`outputs/`)

**Testing**: スクリプトの段階では利用者が実行して検証する。関数に分割する時点でpytestを追加する

**Target Platform**: Linux(WSL2を含む)、CPUのみ

**Project Type**: 1ファイルのコマンドラインスクリプト

**Performance Goals**: CPUで画像1枚を30秒以内に処理する(事前検証では、起動から終了まで約5〜9秒)

**Constraints**: GPUを使わない。準備後はネットワーク接続なしで動く。導入サイズは約1.5GB

**Scale/Scope**: 利用者1人、1回の実行につき画像1枚、検出対象はCOCOの80クラス

未確定の項目はない。選定の根拠は[research.md](research.md)に記載する。

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

憲章v1.1.0に対して確認した。

| 原則 | 設計での対応 | 設計前 | 設計後 |
|---|---|---|---|
| I. シンプルさと学習優先 | 検出はライブラリに任せ、1ファイルで始める。自作するのは引数と入力の確認、CSVの列の整形だけ。しきい値などの意味をコメントで示す | 適合 | 適合 |
| II. 再現性 | `.python-version`と`uv.lock`で版を固定する。モデルは入手元のURLとSHA-256で特定する。実行条件を画面に表示する。乱数を使う処理はない | 適合 | 適合 |
| III. データ・成果物の管理 | `data/`、`models/`、`outputs/`を`.gitignore`で除外する。出典、ライセンス、取得手順をREADMEに書く | 適合 | 適合 |
| IV. ロジックのテスト | 関数に分割する時点で自動テストを用意する。それまでは各段階を実行して検証する | 適合 | 適合 |
| V. 段階的な実装と検証 | 3つのストーリーを1つずつ実装し、利用者の検証が終わるまで次へ進まない。最初から関数に分けない | 適合 | 適合 |
| 範囲と技術的制約 | Python、uv、ruffを使い、CPUだけで動かす。学習の機能を実装しない。モデルのライセンスを記録する | 適合 | 適合 |

違反はない。`ultralytics`には学習の機能も含まれるが、推論に必要な依存であり、学習のために追加する
ものではない。

## Project Structure

### Documentation (this feature)

```text
specs/001-image-object-detection/
├── spec.md
├── plan.md              # このファイル
├── research.md          # 技術選定の根拠と事前検証の結果
├── data-model.md        # 検出結果の項目
├── quickstart.md        # 段階ごとの実行方法と確認点
├── contracts/
│   └── cli.md           # コマンドの引数、表示、出力ファイル
├── checklists/
│   └── requirements.md
└── tasks.md             # /speckit-tasksで作成する
```

### Source Code (repository root)

```text
project-yolo/
├── detect.py            # 全処理を上から順に書くスクリプト
├── pyproject.toml       # 依存とruffの設定
├── uv.lock
├── .python-version
├── .gitignore
├── README.md            # セットアップ、実行手順、出典とライセンス
├── data/                # 入力画像(git対象外)
├── models/              # 学習済みモデル(git対象外)
└── outputs/             # 実行結果(git対象外)
```

**Structure Decision**: `src/`や`tests/`は最初に作らない。憲章の原則Vに従い、`detect.py`の1ファイル
から始め、必要になった時点で分割する。

## 実装の進め方

| 区切り | `detect.py`に足す処理 | 利用者が確認すること |
|---|---|---|
| 準備 | なし(環境、`.gitignore`、画像とモデルの取得) | 依存を導入でき、ファイルの照合に成功する |
| US1 画像 | 入力の確認、検出、描画した画像の保存 | 枠が物体を囲んでいるか |
| US2 数値 | CSVの保存 | CSVと画像が対応しているか |
| US3 しきい値 | `--conf`と`--iou`の引数、範囲の確認 | 値を変えると結果がどう変わるか |
| 見直し | なし(関数へ分割するかを判断する) | 分割の要否 |
| 出力名の変更 | 結果のファイル名にしきい値を含める | しきい値ごとに別のファイルが残るか |

途中の段階だけを実行するための引数は設けない。どの段階でも、その時点の`detect.py`を最後まで実行して
確認する。

各区切りでは、実装、ruffによるリントとフォーマット、実行方法と確認点の提示、利用者の検証、コミットの
順に進める。段階ごとにコミットするので、後から前の段階のコードと見比べられる。

見直しでは、処理の重複や、全体の流れの追いにくさがあるかを利用者と確認する。分割する場合は、機能の
追加と分けて行い、自動テストを用意し、分割の前後でCSVの内容が一致することを確かめる。

出力名の変更は、しきい値を変えた結果を見比べやすくするため、仕上げの後に追加した(FR-013)。
しきい値の表し方は、Pythonの`str`で小数を文字列にしたものとする。同じ値は必ず同じ文字列になり、
違う値は違う文字列になるため、書き方の違いで別のファイルになったり、違う値で上書きしたりしない。

## Complexity Tracking

憲章への違反がないため、記載事項はない。
