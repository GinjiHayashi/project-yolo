"""画像1枚から物体を検出し、枠を描いた画像と、数値の結果(CSV)を保存する。

使い方: uv run detect.py data/street.jpg [--conf 0.25] [--iou 0.5]
"""

import argparse
import csv
import os
import sys
from pathlib import Path

# ultralyticsは、足りないライブラリを実行中に自動で追加することがある。
# uv.lockで固定した環境が変わらないよう、読み込む前に無効にする。
os.environ["YOLO_AUTOINSTALL"] = "false"

from pi_heif import register_heif_opener

# ultralyticsはPillowのImage.openを独自の関数に置き換えるため、先に本来の関数を取り込んでおく
from PIL.Image import open as open_image
from ultralytics import YOLO

# ----- 設定 -----

MODEL_PATH = Path("models/yolo26s.pt")
OUTPUT_DIR = Path("outputs")

# モデルに渡すときの画像の大きさ。長い辺をこのピクセル数に合わせて縮小・拡大する。
# YOLO26sは640で学習されているため、同じ値を使う。
IMAGE_SIZE = 640

# 以下の2つは、しきい値の既定値。実行時に--confと--iouで変更できる。

# 信頼度のしきい値。信頼度は「その物体である確からしさ」を0〜1で表した値で、
# これより低い検出を捨てる。上げると誤検出が減り、見落としが増える。
CONFIDENCE_THRESHOLD = 0.25

# 重なりのしきい値。IoUは2つの枠の重なり具合で、0(重ならない)〜1(完全に一致)になる。
# 1つの物体には複数の枠が出やすいので、同じクラスの枠がこの値を超えて重なる場合は、
# 信頼度が最も高い枠だけを残す。
IOU_THRESHOLD = 0.5

# ----- 1. 入力の確認 -----


def threshold(text):
    """しきい値の引数を、0〜1の小数として読み取る。範囲外なら引数のエラーにする。"""
    try:
        value = float(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"数値を指定してください: {text}") from None
    # 0 <= value <= 1 は、nan(数値でない値)の場合もFalseになるので、nanも除ける
    if not 0 <= value <= 1:
        raise argparse.ArgumentTypeError(f"0〜1の範囲で指定してください: {text}")
    return value


parser = argparse.ArgumentParser(description="画像1枚から物体を検出する")
parser.add_argument("image", type=Path, help="処理する画像のパス(JPEG、PNG、HEIC)")
parser.add_argument(
    "--conf",
    type=threshold,
    default=CONFIDENCE_THRESHOLD,
    help=f"信頼度のしきい値(0〜1、既定値: {CONFIDENCE_THRESHOLD})",
)
parser.add_argument(
    "--iou",
    type=threshold,
    default=IOU_THRESHOLD,
    help=f"重なり(IoU)のしきい値(0〜1、既定値: {IOU_THRESHOLD})",
)
# 引数が正しくない場合、parse_argsは使い方とエラーを表示し、終了コード2で終了する
args = parser.parse_args()

# sys.exitに文字列を渡すと、標準エラー出力に表示し、終了コード1で終了する
if not args.image.is_file():
    sys.exit(f"エラー: 画像が見つかりません: {args.image}")

# HEICはiPhoneの写真の形式。同じ形式の別の拡張子.heifは、使う予定がないため受け付けない
if args.image.suffix.lower() not in {".jpg", ".jpeg", ".png", ".heic"}:
    sys.exit(f"エラー: 対応していない形式です(JPEG、PNG、HEICのみ): {args.image}")

# PillowはそのままではHEICを読めない。ultralyticsは必要になった時点でpi-heifを自動で導入して
# 登録するが、自動での導入は上で無効にしているため、導入済みのpi-heifをここで登録する。
# 登録はPillow全体に効くので、下の確認でも、ultralyticsの検出でもHEICを読めるようになる。
# 撮影時の向きの情報は、読み込むときに反映される(JPEGと同じく、正しい向きの画像が基準になる)。
register_heif_opener()

# 壊れた画像は、検出の途中で原因のわかりにくいエラーになるため、先に読み込んで確かめる
try:
    with open_image(args.image) as image:
        image.load()
except (OSError, SyntaxError) as error:
    sys.exit(f"エラー: 画像として読み込めません: {args.image}({error})")

# ファイルがないと自動でダウンロードされることがあるため、先に確かめる
if not MODEL_PATH.is_file():
    sys.exit(
        f"エラー: モデルが見つかりません: {MODEL_PATH}\n"
        "README.mdの「画像とモデルを取得する」の手順で取得してください。"
    )

# ----- 2. 物体の検出 -----

model = YOLO(MODEL_PATH)

# predictは、前処理(画像の縮小など)、推論、後処理(しきい値での絞り込みなど)をまとめて行う。
# 画像ごとの結果がリストで返るので、1枚目の結果を取り出す。
result = model.predict(
    args.image,
    imgsz=IMAGE_SIZE,
    conf=args.conf,
    iou=args.iou,
    device="cpu",
)[0]

# ----- 3. 結果の出力 -----

# 画像ごとに結果を見比べやすいよう、入力画像の名前(拡張子を除く)のフォルダにまとめて保存する
# (例: outputs/street/)。拡張子だけが違う画像(street.jpgとstreet.heicなど)は、同じフォルダになる。
# エラーで終了した場合に空のフォルダが残らないよう、検出が終わったこの時点で作る。
image_output_dir = OUTPUT_DIR / args.image.stem
try:
    image_output_dir.mkdir(parents=True, exist_ok=True)
except OSError as error:
    # 同じ名前のファイルが既にある場合など
    sys.exit(f"エラー: 結果のフォルダを作れません: {image_output_dir}({error})")

# しきい値を変えた結果を上書きしないよう、ファイル名に使用したしきい値を含める(例: street_conf0.25_iou0.5)。
# ファイル名にも画像名を含め、フォルダの外に取り出しても、どの画像の結果かわかるようにする。
# argparseで小数にしてから文字列に戻すので、0.250と0.25のように書き方だけが違う値は同じ名前になる。
# 同じ画像を同じしきい値で再実行した場合は、以前の結果を上書きする。
output_name = f"{args.image.stem}_conf{args.conf}_iou{args.iou}"

image_output_path = image_output_dir / f"{output_name}_detected.png"
result.save(image_output_path)

# 検出結果を、物体ごとに1行のCSVで保存する。
# 座標は元画像の左上を原点とするピクセル単位で、(x_min, y_min)が枠の左上、(x_max, y_max)が右下。
csv_output_path = image_output_dir / f"{output_name}_detections.csv"
boxes = result.boxes
# 信頼度の高い順に並べる(argsortは昇順なので、flipで逆にする)
order = boxes.conf.argsort().flip(0)
with csv_output_path.open("w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(
        ["class_id", "class_name", "confidence", "x_min", "y_min", "x_max", "y_max"]
    )
    for i in order.tolist():
        class_id = int(boxes.cls[i])
        x_min, y_min, x_max, y_max = boxes.xyxy[i].tolist()
        writer.writerow(
            [
                class_id,
                result.names[class_id],  # クラス番号に対応する名前(例: 2 → car)
                f"{float(boxes.conf[i]):.4f}",
                f"{x_min:.1f}",
                f"{y_min:.1f}",
                f"{x_max:.1f}",
                f"{y_max:.1f}",
            ]
        )

print()
print(f"モデル: {MODEL_PATH}")
print(f"入力サイズ: {IMAGE_SIZE}")
print(f"信頼度のしきい値: {args.conf}")
print(f"重なり(IoU)のしきい値: {args.iou}")
print(f"検出した物体の数: {len(result.boxes)}")
print(f"画像の保存先: {image_output_path}")
print(f"CSVの保存先: {csv_output_path}")
