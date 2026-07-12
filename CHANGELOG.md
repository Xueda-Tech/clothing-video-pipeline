# Changelog

All notable changes to **clothing-video-pipeline** are documented here.

## v5.0.0 — 2026-07-12 · External Release

**🎉 First public release.**

Forked from the private skill `feishu-video-script-analysis` v4.7.0.

### Changed
- **Renamed** from `feishu-video-script-analysis` → `clothing-video-pipeline` (more descriptive for external users).
- **Generalized all hard-coded IDs** to `${ENV_VAR}` placeholders:
  - `AlPTbkE7Ca9N6KsAX0XcCQh3nwD` → `${FEISHU_APP_TOKEN}`
  - `tbl5yoUGyjzhE0ZY` → `${FEISHU_TABLE_ID}`
  - All 10 `fldXxx` field IDs → `${FIELD_ID_XXX}`
  - `~/whisper-env` → `${WHISPER_VENV}`
  - `/home/ubuntu/runs` → `${RUNS_DIR}`
- **Rewrote gemini-vision-replacement.py** to read API key from `APIMART_API_KEY` env var (was hard-coded).
- **Updated lark-cli-lookup.md** to use placeholders in code examples.
- **Added frontmatter** fields: `author`, `license`, `metadata.hermes.{tags, related_skills}`, `metadata.requires.env`.
- **Added new top-level sections**:
  - "🚀 快速开始" with config table & installation instructions
  - "占位符变量速查表" linking placeholders to their meaning
- **Bumped version** 4.7.0 → 5.0.0 (signals public release).
- **Added** this `CHANGELOG.md`, `LICENSE` (MIT), `README.md`, `.env.example`, `.gitignore` to make the repo consumer-ready.

### Preserved (no behavior change)
- All 31 historical pitfalls (numbered in SKILL.md "关键经验").
- Three-way 自洽 validation methodology (v4.1.0).
- AB 款引流 detection & handling (v4.3.0).
- 50–65 age hard rule + verification matrix (v4.6.0).
- All-Chinese spec sheet format for `首帧图提示词` & `优化后脚本` (v4.4.0).
- Seedance 2.0 as the only video model (v4.5.0).

---

## v4.7.0 — 2026-07-04 · Private (last internal version)
(via `feishu-video-script-analysis`)

- Fixed GPT Image 2 漏商品图小装饰（胸针、刺绣、花朵等）问题 → 加 "关键细节" 段落 + Gemini 单项 yes/no 验证。
- Added `+record-upload-attachment` 是追加不是替换 的提醒和清理流程。
- Documented `+record-get` 字段顺序不可靠，必须用 raw API 或按字段名读取。
- Documented `+record-upsert --json @file` 必须用相对路径。
- Documented lark-cli raw API `api GET /open-apis/...` 会误报 missing_scope，应改用封装子命令。

## v4.6.0 — 2026-07-03
- Hard rule: 所有人物 = 50-65 岁保养得好的中老年。
- Iterative prompt 升级策略：失败时按"扩展年龄段 + 列举面部特征 → 加入男女定性句 → 加入气质对比 → 加入皮肤质感 → 加入灰白发"逐步加强。

## v4.5.0 — 2026-07-01
- 统一视频生成模型 = Seedance 2.0（不再分场景挑模型）。
- 报废 Omni-Flash-Ext / Grok 等实验模型，原因：不区分说话人 / 口型错位 / 漂移严重。

## v4.4.0 — 2026-06-25
- 字段格式规范：
  - `首帧图提示词` = 300-500 字符全中文规格书（图片模型输入）
  - `优化后脚本` = 800-1500 字符全中文规格书（视频模型输入）
  - `拆解脚本` = 用户工作笔记（任意长度）
- 废除"先写英文 prompt + 拼接模板"工作流，直接读中文字段。

## v4.3.0 — 2026-06-25
- AB 款引流处理流程：≥3 维度冲突 → 选 A 强行做（剧情沿用 + 服装完全替换）。

## v4.2.0 — 2026-06-25
- 商品图是颜色和花纹的唯一真相源 → 首帧图 prompt 不写具体颜色名称。

## v4.1.0 — 2026-06-25
- 三向自洽验证核心方法论：服装款式 × 剧情动作 × 台词描述。
- 默认处理顺序：改剧情 > 改台词 > 换款式。

## v4.0.0 — 2026-06-25
- 第一版支持"画面嘴型+字幕交叉验证做台词归属"。
- Whisper 转录 + Gemini 抽帧一次性综合问。

## v3.x and earlier
- 仅内部迭代，未公开记录。
