<img src="assets/icon.svg" width="64" height="64" alt="">

# elf

[三面図](assets/character-base-turnaround.svg)を全高650 mmに換算し、左右の股関節と膝にSTS3215を計8個配置する。股関節は胴体からYaw、Roll、Pitchの順に並べるA案を採用し、膝ではサーボの出力軸とすねの回転軸を一致させる。

## 650 mm・膝直結

### RollとPitchの軸間

標準はRollとPitchの間に板を残す軸間32 mmのA案。中央の板を省いた29 mmの短縮案は耐久性に懸念があるため採用しない。[過去の3案の比較図](assets/hip-axis-spacing.png)

`mount` で標準の `original` と比較用の `intersecting` を切り替える。交差案ではRollをPitchの33.5 mm後ろに置き、左右の固定枠が外旋時にぶつかりにくいようYaw軸を10 mm後ろに移した。

| `mount` | RollとPitchの軸間 | 股関節部の前後幅 | 外転30°での膝中心差 | 外旋30°での膝中心差 |
|---|---:|---:|---:|---:|
| `original` | 32 mm | 70.2 mm | 16.6 mm | 2.7 mm |
| `intersecting` | 0 mm | 90.8 mm | 0 mm | 5.8 mm |

交差案は背面側の端がA案より20.6 mm後方に出て、両脚を同時に32°外旋すると左右のYaw固定枠が当たる。

簡易形状では、片脚のみ動かす場合と両脚を左右対称に動かす場合を確認した。各軸を独立に1°刻みで動かし、両案とも外旋30°、外転40°、股関節屈曲100°、膝屈曲120°まで異なる可動部同士の重なりはなかった。複数の軸を同時に動かせる範囲を示す値ではない。

### 全体構成

![元のA案。左から直立、片脚を上げた姿勢、座位、膝の両持ち部](assets/direct-knee.png)

[OpenSCADモデル](cad/direct-knee.scad)の `left` と `right` に `[外旋, 外転, 股関節屈曲, 膝屈曲]` を度単位で指定する。`view` は `mechanism`、`reference`、`overlay` のいずれか。例えば次の指定で素体と機構の左脚を重ねて表示する。

```sh
openscad -D 'pair=false' -D 'view="overlay"' -D 'left=[0,30,0,0]' cad/direct-knee.scad
```

股関節Pitchから膝までの高さは128.3 mm、膝から足裏までは152.0 mm。膝は両ホーンの外面間38.4 mmと左右の側板各3 mmで計44.4 mm。三面図の約40.9 mmに対し、ねじ頭と外装を含めず片側約1.8 mm出る。胴体側の支持枠、締結部、配線、公差は未設計で、印刷用ではない。

### 素体と元のA案（`mount="original"`）の比較

三面図には曲げた姿勢がないため、脚の断面を楕円で近似し、正面図の中心から左右に36単位、高さの座標443の点で股関節の3軸が交わると仮定した。膝中心は左右40.5単位、座標578に置いた。1単位は650/684 mm。赤線はこの仮定で動かした輪郭であり、外装の変形や人体の可動範囲を表すものではない。

![左脚の外旋、外転、屈曲、座位。赤丸は想定した膝中心、青点は機構の膝中心](assets/direct-knee-poses.png)

Pitchは素体と同じ軸を使う。Yawは5.2 mm内側、Rollは32 mm上にある。単軸で同じ角度だけ回したとき、軸間距離を d、回転角を θ とすると、膝中心のずれは 2d sin(θ/2) になる。

![素体の外転30°に対して機構を30°、24.17°、26.1°で動かした場合の膝と足のずれ](assets/direct-knee-abduction.png)

素体を30°外転したときの膝位置を優先すると機構は約24.17°、膝と足裏の両方を近づけるなら約26.1°が目安になる。図の「足」は、直立時に体の中心から左右50単位、座標738に置いた足裏の基準点を指す。角度を補正すると脚の傾きは素体と異なる。

## 旧案：全高500 mmでの股関節の比較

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
