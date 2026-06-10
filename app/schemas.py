"""结构化输出与 API 请求/响应模型。"""

from typing import List, Literal, Optional

from pydantic import BaseModel, Field

Category = Literal["白底主图", "多角度实拍", "细节特写", "场景使用图", "卖点参数图"]


class ProductAnalysis(BaseModel):
    """对上传商品图的理解结果，用于让提示词贴合商品本身。"""

    product_name: str = Field(description="推测的商品名称")
    category: str = Field(description="商品所属类目，如 家居/数码配件/服饰")
    key_features: List[str] = Field(description="从图片中观察到的核心卖点（3-6 条）")
    materials_and_colors: str = Field(description="材质、颜色、表面工艺等外观描述")
    target_scene: str = Field(description="典型使用人群与使用场景")


class ImagePrompt(BaseModel):
    """单张电商图片的生图提示词。"""

    category: Category = Field(description="图片类型")
    index: int = Field(description="该类型内的序号，从 1 开始")
    title: str = Field(description="这张图的一句话定位，如 '正面 45 度白底主图'")
    allows_text: bool = Field(description="该图是否允许出现文字（白底主图/多角度/细节特写必须为 false）")
    prompt_zh: str = Field(description="中文生图提示词，包含主体、背景、光线、机位构图、风格与画质要求")
    prompt_en: str = Field(description="英文生图提示词，与中文版语义一致，供英文生图模型使用")
    negative_prompt: str = Field(description="负面提示词，列出必须避免的元素")
    overlay_text: Optional[str] = Field(
        default=None,
        description="仅 allows_text 为 true 时填写：建议叠加的简短中文文案（卖点/尺寸/对比信息）",
    )
    shooting_notes: str = Field(description="拍摄/排版要点，对应平台审核规范的提醒")


class PromptSet(BaseModel):
    """一次生成的完整提示词集合。"""

    product_analysis: ProductAnalysis
    images: List[ImagePrompt] = Field(description="按轮播顺序排列的全部图片提示词（共 6-9 张）")


class GenerateResponse(BaseModel):
    """HTTP 接口返回体。"""

    result: PromptSet
    model: str
    usage: dict
