# Project Instructions

- 変更を加えたら、feature ブランチを切らずに main に直接コミットし、push までひとまとめで必ず行う。
- 作業は図から始め、図で終える。変更前後を同じ視点・縮尺でレンダリングし、画像を開いて確認する。
- OpenSCAD の `.scad` ファイルは決して使わず、編集・生成もしない。
- 設計は `scripts/solidcraft/` のパラメータを編集し、`python3 -B scripts/solidcraft/build_lower_body.py` で `cad/direct-knee.sc` を再生成する。
- 変更後は `uv run scripts/solidcraft/check_motion.py` で干渉を確認する。
- 結果にはスクリーンショットまたはレンダリング画像を添付する。
- SolidCraft は `.agents/skills/solidcraft-*`、FDM レビューは `.agents/skills/fdm-mechanical-design` に従う。
