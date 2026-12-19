<img src="assets/icon.svg" width="64" height="64" alt="">

# elf

[三面図](assets/character-base-turnaround.svg)を全高500 mmに換算し、左右の股関節と膝にSTS3215を計8個配置する。

## 股関節の配置案

[Open Duck Mini v2の股関節](https://github.com/apirrone/Open_Duck_Mini/blob/v2/docs/assembly_guide.md#assemble-the-hips)を参考に、RollとPitchの駆動側と従動側をコの字の部材でつなぐ。紫がYaw、緑がRoll、青がPitch、橙が膝。下端の橙の棒は膝の回転中心を示す。

![上からA、B、C。左からサーボ配置、両持ちフレーム、正面、側面、90°屈曲](assets/hip-layouts.png)

| 案 | 胴体からの順序 | 直立時の最大幅 × 奥行き | 特徴 |
|---|---|---|---|
| A | Yaw → Roll → Pitch | 100.0 × 61.2 mm | Roll軸はPitch軸の32 mm上。膝サーボの下端から膝軸まで約21 mm残る。 |
| B | Yaw → Roll → Pitch | 100.0 × 72.2 mm | RollサーボをPitchの36 mm後ろに置き、両軸を同じ高さで交差させる。背中側に張り出す。 |
| C | Yaw → Pitch → Roll | 100.6 × 48.3 mm | Roll軸はPitch軸の32 mm下。屈曲とともに外転軸も傾く。膝サーボの下端から膝軸まで約5.6 mmしかない。 |

![各案の正面と側面。赤線は三面図の輪郭と腕の線](assets/hip-fit.png)

三面図との比較ではPitch軸と膝軸の高さをそろえ、側面ではPitch軸を図の中央に置いた。左右のYaw軸間は36 mm、Pitch軸から膝軸までは98.7 mm。最大幅は腰のくびれに収まる幅を意味しない。

[OpenSCADモデル](cad/hip-layouts.scad)の `layout` で `A`、`B`、`C` を切り替える。`flex` は屈曲、`spread` は外転、`yaw` は外旋で、単位は度。`pair=false` で片脚、`frames=false` でサーボ配置のみを表示する。

[SO-101の組立STEP](https://github.com/TheRobotStudio/SO-ARM100/blob/main/STEP/SO101/SO101%20Assembly.step)をもとに、ケースは45.23 × 24.73 × 32 mm、両ホーンの外面間は仮に38.4 mmとした。左右対称に屈曲0〜90°、外転と外旋各0〜20°を独立に2°刻みで動かし、異なる可動部同士に体積の重なりがないことを確認した。ねじ、配線、胴体フレーム、膝リンク、外装は含まない。印刷用データではない。

## 旧案の比較図

### 図1　下半身全体

![左から股関節、直立、片脚を上げた姿勢、座位](assets/lower-body-preview.png)

### 図2　股関節の固定部

![左から斜め前、斜め後ろ、印刷部品のみ、背面](assets/hip-mounts.png)

### 図3　サーボの差し込み方

![上段はRollを下から、下段はPitchを前から差し込む](assets/hip-insertion.png)

### 図4　膝の平行リンク

![左から膝の伸展、屈曲、リンクの段差、外側の取付板](assets/knee-linkage.png)
