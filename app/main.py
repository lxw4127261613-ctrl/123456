"""FastAPI 服务：上传一张商品图，返回整套电商图片生成提示词。"""

import anthropic
from fastapi import FastAPI, File, Form, HTTPException, UploadFile

from .generator import MODEL, SUPPORTED_MEDIA_TYPES, generate_prompts
from .schemas import GenerateResponse

app = FastAPI(
    title="电商图片提示词生成服务",
    description="上传一张商品图，按平台主图规范生成 6-9 条高质量生图提示词"
    "（白底主图 / 多角度实拍 / 细节特写 / 场景使用图 / 卖点参数图）。",
    version="1.0.0",
)

MAX_IMAGE_BYTES = 20 * 1024 * 1024


@app.get("/healthz")
def healthz() -> dict:
    return {"status": "ok", "model": MODEL}


@app.post("/generate", response_model=GenerateResponse)
async def generate(
    image: UploadFile = File(..., description="商品图片（jpeg/png/gif/webp）"),
    num_angles: int = Form(3, description="多角度实拍张数，2-3"),
    num_details: int = Form(2, description="细节特写张数，1-2"),
    num_scenes: int = Form(2, description="场景/使用图张数，1-2"),
    extra_requirements: str | None = Form(None, description="补充要求，如目标平台、风格偏好"),
) -> GenerateResponse:
    if image.content_type not in SUPPORTED_MEDIA_TYPES:
        raise HTTPException(415, f"不支持的图片格式: {image.content_type}")

    image_bytes = await image.read()
    if not image_bytes:
        raise HTTPException(400, "图片内容为空")
    if len(image_bytes) > MAX_IMAGE_BYTES:
        raise HTTPException(413, "图片超过 20MB 上限")

    try:
        result, usage = generate_prompts(
            image_bytes,
            image.content_type,
            num_angles=num_angles,
            num_details=num_details,
            num_scenes=num_scenes,
            extra_requirements=extra_requirements,
        )
    except ValueError as e:
        raise HTTPException(422, str(e))
    except anthropic.RateLimitError:
        raise HTTPException(429, "模型服务限流，请稍后重试")
    except anthropic.APIStatusError as e:
        raise HTTPException(502, f"模型服务错误（{e.status_code}）：{e.message}")
    except anthropic.APIConnectionError:
        raise HTTPException(504, "无法连接模型服务，请检查网络")

    return GenerateResponse(result=result, model=MODEL, usage=usage)
