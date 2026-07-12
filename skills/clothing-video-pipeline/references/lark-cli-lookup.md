# lark-cli 记录查询技巧

不写 Python，直接用 lark-cli 完成所有 Feishu Bitable 操作。

## 已知坑：序号字段不能用 `--filter-json` 筛选

实测 `--filter-json '{"logic":"and","conditions":[["序号","==",11]]}'` 和 `["序号","==","11"]` 都返回 0 条。序号字段类型不是数字也不是普通文本，可能需要走搜索或直接按列表位置。

## 推荐流程：按列表顺序定位 record_id

序号 N 对应 `record_id_list` 的第 N 项：

```bash
# 1. 列出所有 record_id（不返回字段值，最快）
lark-cli base +record-list \
  --base-token ${FEISHU_APP_TOKEN} \
  --table-id ${FEISHU_TABLE_ID} \
  --format json \
  --jq '.data.record_id_list'

# 2. 拿序号 11 的 record_id（举例：第 11 个）
#    record_id = ${RECORD_ID}

# 3. 用 +record-get 拿单条记录的完整数据
lark-cli base +record-get \
  --base-token ${FEISHU_APP_TOKEN} \
  --table-id ${FEISHU_TABLE_ID} \
  --record-id ${RECORD_ID} \
  --format json
```

如果只有一条记录，直接 `+record-list` + `--jq '.data.data[0]'` 也行。

## 字段值数组结构（不是字典）

`+record-get` / `+record-list` 返回的每条记录是 10 元素的 list，按 `field_id_list` 顺序：

```json
[
  null,          // slot[0]: 序号（本表所有记录都返回 null，因为没填值）
  [...],         // slot[1]: 对标视频（附件列表）
  [...],         // slot[2]: 商品图（附件列表）
  "脚本内容...",  // slot[3]: 拆解脚本（文本）
  null,          // slot[4]: 是否发布
  null,          // slot[5]: 二创视频
  null,          // slot[6]: 商品链接
  "提示词...",   // slot[7]: 首帧图提示词
  null,          // slot[8]: 优化后脚本
  [...]          // slot[9]: 首帧图（附件列表）
]
```

`fields` 字段是 list 不是 dict：
```json
"fields": ["序号", "对标视频", "商品图", "拆解脚本", ...]
```

按 ID 取值用 `--field-id` 投影：
```bash
lark-cli base +record-get \
  --base-token <token> --table-id <table_id> \
  --record-id <rid> \
  --field-id 拆解脚本 --field-id 首帧图
```

## 中文键名 + jq 的坑

jq 处理中文键名需要转义，且 `+record-list --field-id` 投影后结构会变（变成 `[null, "文本值"]` 而非带 record_id 的对象）。**不要靠 jq 处理中文字段**，直接用 `+record-get --record-id` 拿到完整 JSON，再用 read_file 读脚本内容。

## `--filter-json` 用法（针对其他字段）

序号字段不行，但其他字段可用：
```bash
# 文本等值
--filter-json '{"logic":"and","conditions":[["标题","==","Launch plan"]]}'
# 包含
--filter-json '{"logic":"and","conditions":[["标题","intersects","urgent"]]}'
# 选项
--filter-json '{"logic":"and","conditions":[["标签","intersects",["P0","Blocked"]]]}'
```

如要按 `fldXXXXX` 字段 ID 写条件，参考 `lark-cli base +record-list --help` 的 Tips。

## 总结：不要包 Python

记录查找/读取完全在 lark-cli 内完成。Python 只用于：
- 处理 Gemini/Whisper 输出
- 视频生成的 Python requests 调用
- 不在 lark-cli 能力内的批量处理