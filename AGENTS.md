# Project Instructions

- 変更を加えたら、feature ブランチを切らずに main に直接コミットし、push までひとまとめで必ず行う。
- 作業は図から始め、図で終える。変更前後を同じ視点・縮尺でレンダリングし、画像を開いて確認する。
- `cad/base-body.sc`（全身素体）と `cad/direct-knee.sc`（下半身機構）は独立した編集対象。どちらも形状は固定しない。既存の履歴を SolidCraft または CLI の `--in` で直接編集し、全体生成で置き換えない。
- 断面やガイドの共有関係を確認し、外形を単純化せず重複定義を避ける。別名保存して再度開き、意図しない形状変更や履歴エラーがないことを確認してから反映する。
- 結果にはスクリーンショットまたはレンダリング画像を添付する。
- SolidCraft は `.agents/skills/solidcraft-*`、FDM レビューは `.agents/skills/fdm-mechanical-design` に従う。
