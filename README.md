# 电商图片提示词生成服务

上传一张商品图片，服务调用 Claude（视觉理解 + 结构化输出）按电商平台主图规范，一次性生成整套高质量生图提示词（中英双语 + 负面提示词 + 文案建议），可直接投喂 Midjourney / 即梦 / 通义万相 / DALL-E 等生图模型。

## 生成内容（对应主图轮播规范）

| # | 图片类型 | 张数 | 可带文字 | 规范要点 |
|---|---|---|---|---|
| 1 | 白底主图 | 1 | 否 | 纯白背景（RGB 255,255,255）、商品居中铺满约 85%、无文字/水印/边框 |
| 2 | 多角度实拍 | 2-3 | 否 | 正面 + 侧面/背面 + 关键结构，光线统一 |
| 3 | 细节特写 | 1-2 | 否 | 材质、做工、核心卖点部位放大 |
| 4 | 场景/使用图 | 1-2 | 可 | 真实使用环境，带代入感，附建议文案 |
| 5 | 卖点/参数图 | 1 | 是 | 标尺寸/功能/对比，放轮播末位 |

每条提示词包含：中文提示词、英文提示词、负面提示词、可带文字图片的建议叠加文案、拍摄/排版要点提醒。

## 快速开始

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-...   # 见 .env.example

# 方式一：命令行
python cli.py 商品图.jpg --extra "目标平台：淘宝"

# 方式二：HTTP 服务
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### HTTP 接口

`POST /generate`（multipart/form-data）：

| 字段 | 类型 | 说明 |
|---|---|---|
| `image` | 文件 | 商品图片，jpeg/png/gif/webp，≤20MB |
| `num_angles` | int | 多角度实拍张数，2-3，默认 3 |
| `num_details` | int | 细节特写张数，1-2，默认 2 |
| `num_scenes` | int | 场景/使用图张数，1-2，默认 2 |
| `extra_requirements` | 文本 | 可选补充要求（目标平台、风格偏好等） |

```bash
curl -X POST http://localhost:8000/generate \
  -F "image=@商品图.jpg" \
  -F "extra_requirements=目标平台：天猫，风格偏简约"
```

返回 JSON 含 `result.product_analysis`（商品理解）、`result.images[]`（按轮播顺序排列的提示词）与 `usage`（token 用量）。交互式文档见 `http://localhost:8000/docs`。

## Docker 部署

```bash
docker build -t ecom-prompts .
docker run -d -p 8000:8000 -e ANTHROPIC_API_KEY=sk-ant-... ecom-prompts
```

## 实现说明

- 模型：`claude-opus-4-8`，启用 adaptive thinking。
- 结构化输出：`client.messages.parse()` + Pydantic schema，保证返回 JSON 始终可解析。
- 系统提示词内置完整的电商图片规范，并打了 `cache_control` 缓存断点——批量处理多张商品图时，规范部分命中缓存，成本显著降低。
- 张数参数等动态内容放在用户消息末尾，不会破坏缓存前缀。
