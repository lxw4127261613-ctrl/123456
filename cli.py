"""命令行用法：python cli.py 商品图.jpg [--angles 3 --details 2 --scenes 2 --extra "目标平台：淘宝"]"""

import argparse
import json
import mimetypes
import sys
from pathlib import Path

from app.generator import generate_prompts


def main() -> None:
    parser = argparse.ArgumentParser(description="根据一张商品图生成整套电商图片提示词")
    parser.add_argument("image", type=Path, help="商品图片路径（jpeg/png/gif/webp）")
    parser.add_argument("--angles", type=int, default=3, help="多角度实拍张数（2-3，默认 3）")
    parser.add_argument("--details", type=int, default=2, help="细节特写张数（1-2，默认 2）")
    parser.add_argument("--scenes", type=int, default=2, help="场景/使用图张数（1-2，默认 2）")
    parser.add_argument("--extra", default=None, help="补充要求，如目标平台、风格偏好")
    parser.add_argument("--json", action="store_true", help="输出原始 JSON 而非可读文本")
    args = parser.parse_args()

    if not args.image.is_file():
        sys.exit(f"找不到图片: {args.image}")
    media_type, _ = mimetypes.guess_type(args.image.name)
    if media_type is None:
        sys.exit("无法识别图片格式，请使用 .jpg/.png/.gif/.webp 文件")

    result, usage = generate_prompts(
        args.image.read_bytes(),
        media_type,
        num_angles=args.angles,
        num_details=args.details,
        num_scenes=args.scenes,
        extra_requirements=args.extra,
    )

    if args.json:
        print(result.model_dump_json(indent=2))
        return

    pa = result.product_analysis
    print(f"商品：{pa.product_name}（{pa.category}）")
    print(f"外观：{pa.materials_and_colors}")
    print(f"卖点：{'；'.join(pa.key_features)}")
    print(f"场景：{pa.target_scene}")
    for img in result.images:
        print("\n" + "=" * 60)
        print(f"[{img.category} #{img.index}] {img.title}  （可带文字：{'是' if img.allows_text else '否'}）")
        print(f"中文提示词：{img.prompt_zh}")
        print(f"英文提示词：{img.prompt_en}")
        print(f"负面提示词：{img.negative_prompt}")
        if img.overlay_text:
            print(f"建议文案：{img.overlay_text}")
        print(f"要点提醒：{img.shooting_notes}")
    print("\n" + "=" * 60)
    print(f"token 用量：{json.dumps(usage, ensure_ascii=False)}")


if __name__ == "__main__":
    main()
