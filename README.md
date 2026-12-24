# elf

全高650 mmに換算し、左右の股関節と膝にSTS3215を計8個配置する。股関節は胴体からYaw、Roll、Pitchの順に並べ、膝ではサーボの出力軸とすねの回転軸を一致させる。

現行モデルは `scripts/solidcraft/` から生成する。腰は骨盤の角を避けるスプライン断面、太ももとすねは三面図の輪郭を基に断面をつないだ中空の外装にした。

## 生成

リポジトリのルートで次を実行すると、`solidcraft-cli` が Python 側の寸法から `cad/direct-knee.sc` を作り直す。SolidCraft で直接編集した内容は再生成前に別名で保存する。

```sh
python3 -B scripts/solidcraft/build_lower_body.py
```
