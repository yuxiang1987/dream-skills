# gzh-webchat-cover 变更记录

## 2026-12-25

- 按用户明确要求，废弃原「路人甲式公众号封面」体系及旧参考样本（`assets/reference-covers/`、`references/sample-map.md`），全面重构为「梦哥 IP 漫画公众号封面」。
- 内置梦哥头像资产 `assets/mengge-avatar.png` 作为唯一固定主角参考图；明确背景、穿着、姿势、道具、构图与文字样式全部按文章内容自由多变，不设固定场景模板。
- 保留 `scripts/compose_cover.py`、`scripts/crop_preview.py` 及「脱离标题可识别」「1:1 居中缩略图不切字」两道发前硬门槛，并同步更新测试用例。
