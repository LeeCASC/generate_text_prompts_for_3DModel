# 批量图像文本描述生成器

使用Qwen模型API批量处理图像并生成文本描述的Python工具。

## 功能特点

- 🖼️ 支持多种图像格式（JPG, PNG, BMP, GIF, WebP等）
- 📁 批量处理整个目录中的图像
- 🔄 自动重试和错误处理
- 📊 实时进度显示
- 💾 结果保存为JSON格式
- ⚙️ 可自定义提示词和模型参数

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方法

### 方法1：命令行使用

```bash
python image_to_text_batch.py --api_key YOUR_API_KEY --image_dir ./images --output_file descriptions.json
```

参数说明：
- `--api_key`: 你的Qwen API密钥（必需）
- `--image_dir`: 包含图像的目录路径（必需）
- `--output_file`: 输出JSON文件名（可选，默认为descriptions.json）
- `--prompt`: 自定义提示词（可选，默认为"请详细描述这张图片的内容"）
- `--model`: 使用的模型名称（可选，默认为qwen-vl-plus）

### 方法2：Python脚本使用

1. 编辑 `example_usage.py` 文件，设置你的API密钥和图像目录
2. 运行脚本：

```bash
python example_usage.py
```

### 方法3：在代码中使用

```python
from image_to_text_batch import QwenImageToText

# 创建处理器
processor = QwenImageToText("your_api_key", model="qwen-vl-plus")

# 批量处理图像
results = processor.batch_process_images(
    image_dir="./images",
    output_file="descriptions.json",
    prompt="请详细描述这张图片的内容"
)

# 处理单张图像
description = processor.generate_text_from_image(
    "path/to/image.jpg",
    "请描述这张图片"
)
```

## 输出格式

处理结果将保存为JSON文件，格式如下：

```json
{
  "/path/to/image1.jpg": "这是一张美丽的风景照片，画面中有一座青山...",
  "/path/to/image2.png": "图片显示了一个现代化的办公环境...",
  "/path/to/image3.jpeg": "这是一张人物肖像照片，画面中的人物..."
}
```

## 支持的图像格式

- JPG/JPEG
- PNG
- BMP
- GIF
- WebP

## 注意事项

1. **API密钥**: 请确保你有有效的Qwen API密钥
2. **图像大小**: 建议图像文件大小不超过10MB
3. **API限制**: 脚本中添加了0.5秒的延迟以避免API限制
4. **网络连接**: 确保网络连接稳定
5. **错误处理**: 脚本会自动跳过处理失败的图像并继续处理其他图像

## 自定义提示词示例

- 基础描述：`"请详细描述这张图片的内容"`
- 风格分析：`"请分析这张图片的艺术风格和构图特点"`
- 情感分析：`"请描述这张图片传达的情感和氛围"`
- 对象识别：`"请识别并描述图片中的主要对象和场景"`
- 详细分析：`"请详细分析这张图片的内容，包括主要对象、场景、颜色、光线、构图等方面"`

## 故障排除

### 常见问题

1. **API密钥错误**
   - 确保API密钥正确且有效
   - 检查API密钥是否有足够的配额

2. **图像文件不存在**
   - 检查图像目录路径是否正确
   - 确保图像文件格式受支持

3. **网络连接问题**
   - 检查网络连接
   - 如果使用代理，请配置代理设置

4. **内存不足**
   - 对于大量图像，建议分批处理
   - 确保系统有足够的内存

### 错误日志

脚本会输出详细的错误信息，包括：
- 文件不存在错误
- API请求失败错误
- 网络连接错误
- 处理异常错误

## 许可证

MIT License 