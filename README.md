<img src="assets/icon.svg" width="64" height="64" alt="">

# elf

[三面図](assets/character-base-turnaround.svg)を基に、全高500 mmの人形の下半身をOpenSCADで仮組みしたモデルです。左右の股関節にSTS3215を3個ずつ配置し、Yawを胴体に固定しています。膝は手動ヒンジ、足首は固定です。

![股関節の配置、片脚を上げた姿勢、座位](assets/lower-body-preview.png)

[下半身モデル](cad/lower-body.scad)をOpenSCADで開き、`left` と `right` に外旋、外転、前方への屈曲、膝の屈曲の順で角度を度単位で指定します。両方を `[0, 0, 90, 90]` にすると座位になります。`show_legs` をオフにすると股関節だけを確認できます。

サーボの外形と軸位置は[STS3215-C001の寸法図](https://files.seeedstudio.com/products/Feetech/108090023_STS3215-C001_Datasheet.pdf#page=6)に基づきます。固定枠は配置検討用で、印刷して組み立てるには、実機に合わせて取付穴、はめ合いの隙間、配線の通り道を設ける必要があります。
