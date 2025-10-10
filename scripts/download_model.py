"""
模型下载脚本
使用modelscope下载Qwen2.5-14B-Instruct模型
"""
import os
from pathlib import Path

try:
    from modelscope import snapshot_download
except ImportError:
    print("请先安装modelscope: pip install modelscope")
    exit(1)


def download_qwen_model():
    """下载Qwen2.5-14B-Instruct模型"""

    model_id = "Qwen/Qwen2.5-14B-Instruct"
    cache_dir = "/root/autodl-tmp/models"

    print(f"开始下载模型: {model_id}")
    print(f"目标目录: {cache_dir}")

    # 创建目录
    Path(cache_dir).mkdir(parents=True, exist_ok=True)

    try:
        # 下载模型
        model_path = snapshot_download(
            model_id,
            cache_dir=cache_dir,
            revision="master"
        )

        print(f"\n模型下载成功!")
        print(f"模型路径: {model_path}")
        print(f"\n请在.env文件中设置:")
        print(f"MODEL_PATH={model_path}")

    except Exception as e:
        print(f"\n模型下载失败: {e}")
        print("\n如果网络问题，可以手动从以下地址下载:")
        print(f"https://modelscope.cn/models/{model_id}")


if __name__ == "__main__":
    download_qwen_model()
