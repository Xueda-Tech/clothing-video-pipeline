# APIMart API 问题记录

> **当前主用视频模型：Omni-Flash-Ext**（2026-06 切换）。Seedance 2.0 相关记录保留作为历史排查参考。

## Gemini模型名称

### 正确模型名
- `gemini-2.5-pro` ✅ — 多模态，支持图片分析，可用于视频逐帧拆解

### 不存在的模型名
- `gemini-3.1-pro` ❌ — 返回503 model_not_found
- `gemini-3-pro` ❌ — 返回503 model_not_found
- `gemini-pro` ❌ — 返回503 model_not_found
- `gemini-1.5-pro` ❌ — 返回503 model_not_found
- `google/gemini-3.1-pro` ❌ — 返回503 model_not_found
- `google/gemini-2.5-pro` ❌ — 返回503 model_not_found

### 视频分析方法
- APIMart无专用视频理解端点（`/v1/video-understand/`、`/v1/video/`均404）
- 正确方式：ffmpeg提取帧 → base64编码 → `/v1/chat/completions` 的image_url格式
- 直接传video_url的base64数据不会被Gemini识别（会生成虚构内容）

## doubao-seedance-2.0 视频生成问题（历史记录）

### 问题描述
使用 `/v1/images/generations` 端点调用 `doubao-seedance-2.0` 模型进行视频生成时，所有请求都失败。

### 错误信息
```json
{
  "error": {
    "code": "InvalidParameter",
    "message": "the parameter ratio specified in the request is not valid for model doubao-seedance-2-0 in t2v"
  }
}
```

### 已尝试的尺寸（全部失败）
- 标准尺寸：1024x1024, 720x1280, 1280x720, 512x512, 256x256, 128x128
- 非标准比例：各种0.x的小数尺寸（0.5x0.5, 0.25x0.25, 0.125x0.125等）
- 极小尺寸：16x16, 8x8, 4x4, 2x2, 1x1

### 可能原因
1. **API端点错误**：视频生成可能需要 `/v1/videos/generations` 而非 `/v1/images/generations`
2. **参数格式错误**：可能需要 `aspect_ratio` 而非 `size`，或者需要特定的宽高比格式（如 "16:9", "9:16", "1:1"）
3. **模型配置问题**：APIMart上的seedance2.0模型可能未正确配置t2v功能
4. **需要额外参数**：可能需要指定视频时长、帧率等

### 替代方案（2026-06 切换后）
主用：**Omni-Flash-Ext**（当前视频模型）。
APIMart支持的其他备选视频模型：
- kling-v3 / kling-v3-omni
- sora-2 / sora-2-pro
- wan2.6 / wan2.7
- veo3.1
- viduq3
- doubao-seedance-4-0 / doubao-seedance-4-5

### 相关模型列表（历史）
```
doubao-seedance-2.0
doubao-seedance-2.0-face
doubao-seedance-2.0-fast
doubao-seedance-2.0-fast-face
doubao-seedance-4-0
doubao-seedance-4-5
```