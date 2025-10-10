"""
数据库重建脚本
用于V2升级后重建数据库结构
"""
import sys
import os
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config import settings
from src.database.operations import init_db
from loguru import logger


def rebuild_database():
    """重建数据库"""

    print("=" * 60)
    print("CO2技术文献信息提取系统 - 数据库重建")
    print("=" * 60)
    print()

    db_path = settings.database_path

    if db_path and db_path.exists():
        print(f"⚠️  发现现有数据库: {db_path}")
        print()
        response = input("是否删除现有数据库并重建？(yes/no): ")

        if response.lower() not in ['yes', 'y']:
            print("\n操作已取消")
            return

        try:
            os.remove(db_path)
            print(f"✓ 已删除旧数据库: {db_path}")
        except Exception as e:
            print(f"✗ 删除失败: {e}")
            return

    print("\n正在创建新数据库...")

    try:
        init_db()
        print(f"✓ 数据库创建成功: {db_path or settings.database_url}")
        print()
        print("数据库结构（V2版本）：")
        print("  - 基本信息字段: 4个")
        print("  - 技术原理字段: 3个 (新增)")
        print("  - 技术参数字段: 6个")
        print("  - 经济性字段: 5个")
        print("  - 环境效益字段: 4个")
        print("  - 效果场景字段: 4个 (新增)")
        print("  - 技术现状字段: 4个 (新增)")
        print("  - 技术趋势字段: 3个 (新增)")
        print("  - 关键问题字段: 5个 (新增)")
        print("  - 文献信息字段: 6个")
        print("  - 元数据字段: 5个")
        print("  - 时间戳字段: 2个")
        print("  ---")
        print("  总计: 50个字段（V1: 31个 → V2: 50个）")
        print()
        print("✓ 数据库重建完成！")
        print()
        print("下一步：")
        print("  1. 上传PDF文件到 papers/ 目录")
        print("  2. 运行 python scripts/process_all.py 批量处理")
        print("  3. 或启动Web服务进行单个文件处理")

    except Exception as e:
        print(f"✗ 数据库创建失败: {e}")
        logger.error(f"数据库重建失败: {e}")
        sys.exit(1)

    print("=" * 60)


if __name__ == "__main__":
    try:
        rebuild_database()
    except KeyboardInterrupt:
        print("\n\n操作已取消")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n发生错误: {e}")
        sys.exit(1)
