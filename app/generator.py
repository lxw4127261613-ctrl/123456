"""调用 Claude 视觉 + 结构化输出，生成电商图片提示词。"""

import base64

import anthropic

from .schemas import PromptSet
from .spec import SYSTEM_PROMPT, build_user_text

MODEL = "claude-opus-4-8"

_client = anthropic.Anthropic()

SUPPORTED_MEDIA_TYPES = {"image/jpeg", "image/png", "image/gif", "image/webp"}


def generate_prompts(
    image_bytes: bytes,
    media_type: str,
    *,
    num_angles: int = 3,
    num_details: int = 2,
    num_scenes: int = 2,
    extra_requirements: str | None = None,
) -> tuple[PromptSet, dict]:
    """输入一张商品图，返回结构化的整套提示词与 token 用量。"""
    if media_type not in SUPPORTED_MEDIA_TYPES:
        raise ValueError(f"不支持的图片格式: {media_type}，仅支持 {sorted(SUPPORTED_MEDIA_TYPES)}")
    if not 2 <= num_angles <= 3:
        raise ValueError("多角度实拍张数须为 2-3")
    if not 1 <= num_details <= 2:
        raise ValueError("细节特写张数须为 1-2")
    if not 1 <= num_scenes <= 2:
        raise ValueError("场景/使用图张数须为 1-2")

    image_data = base64.standard_b64encode(image_bytes).decode("utf-8")

    response = _client.messages.parse(
        model=MODEL,
        max_tokens=16000,
        thinking={"type": "adaptive"},
        system=[
            {
                "type": "text",
                "text": SYSTEM_PROMPT,
                "cache_control": {"type": "ephemeral"},
            }
        ],
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": media_type,
                            "data": image_data,
                        },
                    },
                    {
                        "type": "text",
                        "text": build_user_text(num_angles, num_details, num_scenes, extra_requirements),
                    },
                ],
            }
        ],
        output_format=PromptSet,
    )

    result = response.parsed_output
    if result is None:
        raise RuntimeError(f"模型未返回有效结构化结果，stop_reason={response.stop_reason}")

    usage = {
        "input_tokens": response.usage.input_tokens,
        "output_tokens": response.usage.output_tokens,
        "cache_creation_input_tokens": response.usage.cache_creation_input_tokens,
        "cache_read_input_tokens": response.usage.cache_read_input_tokens,
    }
    return result, usage
