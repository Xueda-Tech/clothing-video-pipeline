# Clothing Video Pipeline · 服装带货短视频流水线

End-to-end AI agent skill that turns a single Feishu bitable row into
a publish-ready 中老年女装/服饰带货 short video (10s 9:16, with audio).

```
对标视频 + 商品图  ───►  Whisper+Gemini 拆解脚本
                    ───►  三向自洽验证 (服装×剧情×台词)
                    ───►  优化后脚本 + 首帧图提示词
                    ───►  GPT Image 2 首帧图
                    ───►  Seedance 2.0 完整视频
                    ───►  全部上传回飞书
```

- **Skill name**: `clothing-video-pipeline`
- **Version**: 5.0.0 (external, public)
- **Original (private)**: `feishu-video-script-analysis` v4.7.0
- **Audience age hard rule**: 50–65 中老年 (外观保养好，但必有明显皱纹/松弛/灰白发等中老年面部特征至少 2 项)

---

## 适用场景

Use this Skill when the agent user wants to:

- Mass-produce 老人类似年龄 / 中老年 / 父母类 clothing short videos for 抖音 / 视频号 / YouTube Shorts 等 shorts platforms.
- Repurpose 对标视频 into 商品图对应的二创 — preserving plot structure while swapping in the actual 服装 described in the product photos.
- Run a 50-65 age-targeted video ad 流水线 where every output is checked for "looks like middle-aged, not young" via Gemini Vision before being accepted.

**不要 use for:**

- 一般 lifestyle / fashion / youth-targeted videos — the 50-65 age rule 会强行偏老。
- 拆解 other 短视频 platforms' 一比一复刻 (i.e. faithful clone) — this is optimization, not copy.
- 西方市场 / English-speaking audience — the script format 强制 all-Chinese prompt.

---

## 前置条件

| 依赖 | 来源 | 安装方式 |
|---|---|---|
| `lark-cli` | [feishu-cli-setup](../social-media/feishu-cli-setup/SKILL.md) skill | `sudo npm install -g @larksuite/cli` |
| `ffmpeg` | 系统 | `sudo apt install ffmpeg` |
| `whisper` | openai/whisper | `pip install openai-whisper` (建议单独 venv) |
| APIMart account | https://apimart.ai | 注册 + 充值 USD (单价 ~$0.66/10s 视频) |

---

## 快速开始

### 1. 准备飞书多维表格

表里至少需要下列字段（字段名可自定义，但下面 11 个 ID 都得在 `.env` 中显式配置）：

| 字段名 | 类型 | 用途 |
|---|---|---|
| 序号 | 自动编号 | 业务编号（与 record_id_list 区分） |
| 对标视频 | 附件 | 来源短视频（必填） |
| 商品图 | 附件 | 1–6 张产品照（必填） |
| 拆解脚本 | 长文本 | agent 写入详细三向自洽分析（任意长度） |
| 优化后脚本 | 长文本 | agent 写入视频模型用的精简规格书（800–1500 字符） |
| 首帧图提示词 | 长文本 | agent 写入图片模型用的规格书（300–500 字符） |
| 首帧图 | 附件 | GPT Image 2 渲染结果 |
| 二创视频 | 附件 | Seedance 2.0 渲染结果 |
| 测试视频 | 附件 | (预留) |
| 是否发布 | 复选框 | 最终审核勾选 |
| 商品链接 | URL | (可选) |

### 2. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env：把每个占位符替换成你的真实 ID / key
source .env
```

### 3. lark-cli 授权（首次）

```bash
lark-cli config bind --identity user-default
# 用飞书 App 扫描输出的 QR 码
lark-cli auth status  # 确认 scope 包含 base:record:read/write
```

### 4. 让 agent 加载 Skill 并执行

agent 应该把本仓库的 `skills/clothing-video-pipeline/SKILL.md` 加载后，对飞书表说：

> 完成 row N
> 拆解表格第 N 行
> 从表格里挑两条做

agent 会**完整**串完：拆解 + 三向自洽 + 首帧图 (上传飞书) + **等用户确认** + 视频 (上传飞书) + 字段回写。

---

## 工作流概览

### `Step 1` 读飞书记录
- 用 `lark-cli base +record-list --jq '.data.record_id_list'` 拿所有 record_id
- "Row N" = `record_id_list[N-1]`（不是"序号"字段值，因为用户会删前面行）
- `references/lark-cli-lookup.md` 有完整速查

### `Step 2` 下载素材
- 对标视频 → `${RUNS_DIR}/${RECORD_ID}/ref_video.mp4`
- 商品图（1–6 张）→ 同目录 `product_images/`

### `Step 3` Whisper 转录 + Gemini 抽帧
- ffmpeg 抽 5 帧（11s 视频抽 1s/3s/5s/7s/9s 帧）
- Whisper 转中文台词 + 时间戳
- **Gemini 一次性综合问**（5 帧 +1 段台词），要求返回"逐句台词归属"

### `Step 4` 三向自洽验证
**核心方法论**（v4.1.0）：

| 三元组维度 | 冲突处理优先级 |
|---|---|
| 服装款式 × 剧情动作 | 冲突 → 改剧情动作（首选）|
| 剧情台词 × 服装款式 | 冲突 → 改台词描述词（次选）|
| 全部冲突 | 冲突 → 换商品图款式（最差）|

**绝对禁止**：写违心描述（如紧身旗袍写"宽松舒适"）。详见 SKILL.md §5.1。

### `Step 4.5` AB 款引流检测（v4.3.0）
如果 ≥3 个维度同时冲突（颜色+款式+风格全错），基本是 AB 款引流（视频里穿的不是商品图款）。详见 SKILL.md §5.2。

### `Step 5` 生成拆解脚本
落 `${FIELD_ID_ANALYSIS_SCRIPT}` 字段（任意长度，含三向自洽、首帧图原始 prompt 等）。

### `Step 6` 生成首帧图
- 读 `${FIELD_ID_FIRST_FRAME_PROMPT}` 字段值（中文字符串 → 直接传给 GPT Image 2）
- 加 ≤1 张商品图作参考
- Gemini 验证：年龄、装饰元素、服装细节
- 上传飞书 `${FIELD_ID_FIRST_FRAME}` 字段
- **等用户确认**

### `Step 7` 生成视频
- 读 `${FIELD_ID_OPTIMIZED_SCRIPT}` 字段值（中文字符串 → 直接传给 Seedance 2.0）
- `references/gemini-vision-replacement.py` 验证多帧
- 上传飞书 `${FIELD_ID_FINAL_VIDEO}` 字段

### `Step 8` 字段回写 + 回读验证
所有 upsert 必须用**字段 ID**（`fldXXX`），不能用字段名。

---

## 30 条历史踩坑（已编入 SKILL.md）

按编号顺序，最关键的 8 条：

| # | 坑 | 防 |
|---|---|---|
| 5 | 维度冲突 AB 款引流没识别 | 全跑 v4.3.0 检测 |
| 7 | lark-cli field id 当字段名用 | 仅用 `fldXXX` 形式 |
| 21 | vision_analyze 工具不可用 | 必须用 Gemini 经 APIMart |
| 22 | 首帧是背影 | 重写为正面展示优先 |
| 23 | `+record-upload-attachment` 是追加非替换 | 重跑前先清空字段 |
| 25 | 字段格式混入三向自洽 | 字段必须精简规格书 |
| 27 | `--output` 静默丢文件 | 必须先 cd + 用文件名 |
| 28 | `--json @file` 绝对路径报错 | 必须先 cd + 用相对路径 |

完整 31 条见 `skills/clothing-video-pipeline/SKILL.md` §关键经验。

---

## 目录结构

```
.
├── README.md                       ← 你正在读
├── LICENSE                         ← MIT
├── CHANGELOG.md                    ← v1 → v5.0.0 演进
├── .env.example                    ← 必备环境变量模板
├── .gitignore
└── skills/
    └── clothing-video-pipeline/
        ├── SKILL.md                ← 主文档（被 agent 加载）
        └── references/
            ├── lark-cli-lookup.md            ← 飞书表查询速查
            ├── apimart-issues.md             ← APIMart 历史坑
            └── gemini-vision-replacement.py  ← 视觉验证脚本
```

---

## 成本预估（按 APIMart 单价，2026-07）

| 操作 | 模型 | 单价 |
|---|---|---|
| 首帧图 1 张 | gpt-image-2 | ~$0.006–0.012 |
| 视频 10s 9:16 480p | doubao-seedance-2.0 | ~$0.66 |
| Gemini 视觉验证 1 次 | gemini-2.5-flash-nothinking | ~$0.001 |
| Whisper 转录 1 分钟音频 | openai-whisper small | 本地免费 |

**单 Row 全流程 ~ $0.70**。提交视频前必须查 `/v1/user/balance`，余额 <$0.65 直接 `payment_required` 拒绝。

---

## 验证（首次安装后跑一遍）

```bash
# 1. 语法 / frontmatter 校验
python3 -c "
import yaml, re, pathlib
content = pathlib.Path('skills/clothing-video-pipeline/SKILL.md').read_text()
assert content.startswith('---'), 'frontmatter must start at byte 0'
m = re.search(r'\n---\s*\n', content[3:])
fm = yaml.safe_load(content[3:m.start()+3])
assert 'name' in fm and 'description' in fm
assert len(fm['description']) <= 1024
assert len(content) <= 100_000, f'file too big: {len(content)}'
print('OK')
"

# 2. Python 脚本 sanity
python3 skills/clothing-video-pipeline/references/gemini-vision-replacement.py --help  # 看 docstring

# 3. lark-cli 联调
echo '$FEISHU_APP_TOKEN' | lark-cli auth status
```

---

## License

MIT — 详见 [LICENSE](./LICENSE)。
