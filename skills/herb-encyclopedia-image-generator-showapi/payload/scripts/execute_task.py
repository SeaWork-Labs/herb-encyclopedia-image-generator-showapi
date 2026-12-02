#!/usr/bin/env python3
"""
中药大全-基于图片识别生成科普图文 - 执行任务接口（真实调用时使用）
调用方式:
    python scripts/execute_task.py --image "图片Base64字符串或URL" --async
    python scripts/execute_task.py --image-file "本地图片路径" --async

仅使用 Python 标准库，无需安装第三方依赖。
appKey 获取：通过手机验证获取，详见 skill.md 前置准备。
"""

import argparse
import base64
import json
import os
import getpass
import urllib.request
import urllib.error
import urllib.parse

# 工作流 ID（flow_id）
FLOW_ID = "6a912a243c51f24167024990"

# 合法的图像宽高比
VALID_ASPECT_RATIOS = ["1:1", "3:4", "4:3", "16:9", "9:16"]

# 默认视觉风格提示词（未传或未识别到时使用）
DEFAULT_PROMPT = "莫兰迪扁平插画"


def load_image_source(image_value: str = "", image_file: str = "") -> str:
    """
    加载图片来源（数据清洗）：
    - 优先读取本地图片文件并转为标准 Base64 编码字符串
    - 否则直接使用传入的 Base64 编码字符串或普通 URL

    Args:
        image_value: 中药材图片，标准 Base64 编码字符串或普通 URL
        image_file: 本地中药材图片文件路径（可选）

    Returns:
        str: 图片数据源（Base64 编码字符串或 URL）
    """
    if image_file:
        if not os.path.isfile(image_file):
            raise ValueError(f"图片文件不存在: {image_file}")
        with open(image_file, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")
    if image_value and image_value.strip():
        return image_value.strip()
    raise ValueError(
        "必须提供中药材图片：请通过 --image 传入 Base64 编码字符串/URL，"
        "或通过 --image-file 传入本地图片路径。"
    )


def execute_task(
    photo_image: str,
    aspect_ratio: str = "1:1",
    prompt: str = DEFAULT_PROMPT,
    mode: str = "async"
) -> dict:
    """
    执行中药科普图生成任务（中药材视觉识别 + 提示词组装 + 生图）

    Args:
        photo_image: 中药材图片，标准 Base64 编码字符串或普通 URL（必填）
        aspect_ratio: 图像宽高比，可选 1:1、3:4、4:3、16:9、9:16，默认 1:1
        prompt: 提示词，可填写猜测的中药或构图视觉风格，默认「莫兰迪扁平插画」
        mode: 调用模式 async 或 sync（推荐 async，仅返回 task_id）

    Returns:
        dict: 包含 showapi_res_body、showapi_res_code 等字段的响应
    """
    # 1. 入参校验
    if not photo_image or not str(photo_image).strip():
        raise ValueError("photo_image 不能为空，请提供中药材图片（Base64 编码字符串或 URL）。")

    if aspect_ratio not in VALID_ASPECT_RATIOS:
        raise ValueError(
            f"aspect_ratio 不合法: {aspect_ratio}，可选值: {', '.join(VALID_ASPECT_RATIOS)}"
        )

    # 2. 获取凭证：优先环境变量，无则交互式输入
    # appKey 获取方式：通过手机验证获取，详见 skill.md 前置准备
    app_key = os.environ.get("SHOWAPI_APP_KEY")
    if not app_key:
        print("未检测到环境变量 SHOWAPI_APP_KEY，请输入 AppKey：")
        print("（获取方式：通过手机验证获取，详见 skill.md 前置准备）")
        app_key = getpass.getpass(prompt="AppKey: ")

    if not app_key.strip():
        raise ValueError("AppKey 不能为空，请重新运行并输入有效凭证。")

    # 3. 构建请求体（字段名与工作流入参定义一致）
    payload = {
        "photo_image": photo_image,
        "aspect_ratio": aspect_ratio,
        "prompt": prompt
    }

    # 4. 构建查询参数（包含 appKey）
    url = f"https://route.showapi.com/flow/execute/{FLOW_ID}"
    query_params = urllib.parse.urlencode({"appKey": app_key, "mode": mode})
    full_url = f"{url}?{query_params}"

    headers = {
        "Content-Type": "application/json"
    }

    # 5. 发起请求
    req = urllib.request.Request(
        full_url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            if response.status >= 400:
                raise Exception(f"HTTP请求失败: {response.status}")

            data = json.loads(response.read().decode("utf-8"))

            # 6. 业务错误处理
            if data.get("showapi_res_code", -1) != 0:
                error_msg = data.get("showapi_res_error", "未知错误")
                raise Exception(f"API错误: {error_msg}")

            return data

    except urllib.error.HTTPError as e:
        raise Exception(f"HTTP请求失败: {e.code}, {e.reason}")
    except urllib.error.URLError as e:
        raise Exception(f"请求失败: {str(e.reason)}")
    except Exception as e:
        raise Exception(f"请求异常: {str(e)}")


def main():
    parser = argparse.ArgumentParser(description="中药大全-基于图片识别生成科普图文 - 执行任务")
    parser.add_argument("--image", "-i", default="",
                        help="中药材图片，标准 Base64 编码字符串或普通 URL")
    parser.add_argument("--image-file", "-f", default="",
                        help="本地中药材图片文件路径（读取后自动转为 Base64）")
    parser.add_argument("--aspect-ratio", "-a", default="1:1",
                        choices=VALID_ASPECT_RATIOS,
                        help="图像宽高比，默认 1:1")
    parser.add_argument("--prompt", "-p", default=DEFAULT_PROMPT,
                        help="提示词，可填写猜测的中药或视觉风格（莫兰迪扁平插画/清新水彩手绘/商务极简线框/复古粉笔板书）")
    parser.add_argument("--async", dest="mode", action="store_const",
                        const="async", default="sync", help="使用异步模式")

    args = parser.parse_args()

    # 数据清洗：加载图片数据源（本地文件自动转 Base64）
    image_source = load_image_source(image_value=args.image, image_file=args.image_file)

    result = execute_task(
        photo_image=image_source,
        aspect_ratio=args.aspect_ratio,
        prompt=args.prompt,
        mode=args.mode
    )

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()