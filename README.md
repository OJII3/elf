<img src="assets/icon.svg" width="64" height="64" alt="">

# elf

[三面図](assets/character-base-turnaround.svg)を全高650 mmに換算し、左右の股関節と膝にSTS3215を計8個配置する。股関節は胴体からYaw、Roll、Pitchの順に並べ、膝ではサーボの出力軸とすねの回転軸を一致させる。

![外装を付けた下半身の正面、斜め前、座位](assets/direct-knee-solidcraft.png)

現行モデルは [cad/direct-knee.sc](cad/direct-knee.sc)。腰は骨盤の角を避けるスプライン断面、太ももとすねは三面図の輪郭を基に断面をつないだ中空の外装にした。

## 生成

リポジトリのルートで次を実行すると、`solidcraft-cli` が Python 側の寸法から `cad/direct-knee.sc` を作り直す。SolidCraft で直接編集した内容は再生成前に別名で保存する。

```sh
python3 -B scripts/solidcraft/build_lower_body.py
```

## 可動範囲

```sh
uv run scripts/solidcraft/check_motion.py
```

全外装を付けたまま、股関節と膝を曲げた姿勢の立体干渉を1°刻みで検査する。股関節の前曲げ91°、後ろ曲げ20°、外転32°、内外旋各30°、膝の屈曲95°までの検査点では接触なし。通電時の指令限界ではなく、ねじ類と配線は含まない。
