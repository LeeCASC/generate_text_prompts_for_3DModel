import os
import math
import base64
from io import BytesIO
from PIL import Image
from pathlib import Path
from random import sample
import json
import dashscope
# from dashscope import MultiModalConversation
from openai import OpenAI

# 🧠 设置代理（如有）
# os.environ["http_proxy"] = "http://172.18.4.27:7890"
# os.environ["https_proxy"] = "http://172.18.4.27:7890"

# ✅ 设置 API Key
dashscope.api_key = "sk-xxxxx"  # 替换为你自己的 key
client = OpenAI(
    # 若没有配置环境变量，请用百炼API Key将下行替换为：api_key="sk-xxx",
    api_key="sk-xxxxx",
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)

# 拼接图像
def concat_images_grid(images, grid_size=None):
    n = len(images)
    if grid_size is None:
        cols = math.ceil(n ** 0.5)
        rows = math.ceil(n / cols)
    else:
        rows, cols = grid_size
    w, h = images[0].size
    grid_img = Image.new('RGB', (cols * w, rows * h))
    for idx, img in enumerate(images):
        row, col = divmod(idx, cols)
        grid_img.paste(img, (col * w, row * h))
    grid_img.resize((768, 512))
    return grid_img

def image_to_base64(image: Image.Image):
    buffer = BytesIO()
    image.save(buffer, format="JPEG")
    return base64.b64encode(buffer.getvalue()).decode("utf-8")

def qwen_vl_describe_image(image: Image.Image, prompt: str, model="qwen-vl-max"):
    base64_img = image_to_base64(image)
    try:
        completion = client.chat.completions.create(
            model="qwen-vl-max-latest", # 此处以qwen-vl-max-latest为例，可按需更换模型名称。模型列表：https://help.aliyun.com/model-studio/getting-started/model
            messages=[
                {
                    "role": "system",
                    "content": [{"type":"text","text": "You are a helpful assistant."}]},
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/png;base64,{base64_img}"}, 
                        },
                        {"type": "text", "text": prompt},
                    ],
                }
            ],
        )
        print(completion.choices[0].message.content)
        return completion.choices[0].message.content.strip()
    except Exception as e:
        return f"[Qwen-VL error]: {str(e)}"

# Qwen-Plus 文本摘要模型（可改成 qwen-max、qwen-turbo）
def qwen_generate_text(prompt: str, model="qwen-plus", temperature=0.7, max_tokens=600):
    from dashscope import Generation
    response = Generation.call(
        model=model,
        prompt=prompt,
        temperature=temperature,
        top_p=0.8,
        max_tokens=max_tokens
    )
    return response.output.text.strip()

# Prompt 模板
step1_prompt = """Please describe the details of the 3D object. The description will be used for a text-to-3D model. Provide part-wise shape, color, and geometry. Avoid imagination and do not describe the background."""

def get_step2_prompt(detailed_caption):
    return f"""
This is a hard problem. Carefully summarize the given caption describing the 3D object. The caption will be used for a text-to-3D model.

Ensure the summary is concise and avoids hallucination.

Provide TEN versions of the caption, one per line. The first should be ~12 words, the last ≤5 words. No formatting.

Raw captions:
<detailed_captions>: {detailed_caption}
"""

# 处理单个资产
def process_3d_asset(asset_dir: Path, num_views=6):
    image_paths = sorted(asset_dir.glob("*.png"))
    images = [Image.open(p).convert("RGB") for p in sample(image_paths, num_views)]
    grid_image = concat_images_grid(images)
    
    # 保存grid_image为jpg图像
    grid_image.save(f"{asset_dir.name}_grid.jpg", "JPEG", quality=100)

    # 🧠 用 Qwen-VL 图像输入生成详细描述
    detailed_caption = qwen_vl_describe_image(grid_image, step1_prompt)

    # 🧠 再用文本模型生成简洁版本
    summary_prompt = get_step2_prompt(detailed_caption)
    summary_text = qwen_generate_text(summary_prompt)

    summaries = [line.strip() for line in summary_text.split("\n") if line.strip()]

    return {
        "detailed": detailed_caption,
        "summaries": summaries[:5]
    }

# 批处理所有资产
asset_root = Path("./JS_1000_img_40")
all_results = {}
import time
# single
asset_folder = 'Airplane'
asset_id = 'A-6'
asset_path = Path(f"{asset_root}/{asset_folder}/{asset_id}")
print(f"🌀 Processing: {asset_folder}/{asset_id}")
start_time = time.time()
result = process_3d_asset(asset_path)
print(result)
print(f"✅ Finished: {asset_folder}/{asset_id}")
print(f"🕒 Time taken: {time.time() - start_time:.2f} seconds")


# all
# for asset_folder in asset_root.iterdir():
#     if asset_folder.is_dir():
#         for asset_id in asset_folder.iterdir():
#             print(f"🌀 Processing: {asset_folder.name}/{asset_id.name}")
#             start_time = time.time()
#             try:
#                 result = process_3d_asset(Path(f"{asset_root}/{asset_folder.name}/{asset_id.name}"))
#                 all_results[f"{asset_folder.name}/{asset_id.name}"] = result["summaries"]
#                 print(f"✅ Finished: {asset_folder.name}/{asset_id.name}")
#                 print(f"🕒 Time taken: {time.time() - start_time:.2f} seconds")
#             except Exception as e:
#                 print(f"❌ Failed: {asset_folder.name} — {e}")

# # 保存输出
# with open("js_1000_qwen_captions.json", "w") as f:
#     json.dump(all_results, f, indent=2, ensure_ascii=False)

# # 读取difference.txt并处理每个资产
# print("开始处理difference.txt中的资产...")

# # 读取difference.txt文件
# with open("difference.txt", "r", encoding="utf-8") as f:
#     difference_items = [line.strip() for line in f.readlines() if line.strip()]

# print(f"从difference.txt中读取到 {len(difference_items)} 个资产")

# # 循环处理每个资产
# for item in difference_items:
#     asset_path = asset_root / item
#     print(f"🌀 Processing: {item}")
#     start_time = time.time()
    
#     try:
#         if asset_path.exists() and asset_path.is_dir():
#             result = process_3d_asset(asset_path)
#             all_results[item] = result["summaries"]
#             print(f"✅ Finished: {item}")
#             print(f"🕒 Time taken: {time.time() - start_time:.2f} seconds")
#         else:
#             print(f"❌ Directory not found: {item}")
#     except Exception as e:
#         print(f"❌ Failed: {item} — {e}")

# # 保存输出
# with open("js_1000_qwen_captions_others.json", "w") as f:
#     json.dump(all_results, f, indent=2, ensure_ascii=False)

# print("所有任务完成！结果已保存到 js_1000_qwen_captions_others.json")




