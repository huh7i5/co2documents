"""
批量处理脚本
自动处理papers目录下的所有PDF文件
"""
import sys
from pathlib import Path
from tqdm import tqdm

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config import settings
from src.database.operations import init_db, save_technology
from src.llm.extractor import TechnologyExtractor
from loguru import logger


def setup_logging():
    """配置日志"""
    log_file = Path(settings.logs_dir) / "process_all.log"
    logger.add(
        log_file,
        rotation="10 MB",
        retention="7 days",
        level="INFO"
    )


def process_all_pdfs():
    """处理所有PDF文件"""

    print("=" * 60)
    print("CO2技术文献信息提取系统 - 批量处理")
    print("=" * 60)

    # 设置日志
    setup_logging()

    # 初始化数据库
    print("\n初始化数据库...")
    init_db()

    # 获取所有PDF文件
    papers_dir = Path(settings.papers_dir)
    pdf_files = list(papers_dir.glob("*.pdf"))

    if not pdf_files:
        print(f"\n在 {papers_dir} 目录下没有找到PDF文件")
        return

    print(f"\n找到 {len(pdf_files)} 个PDF文件")
    print("\n开始处理...\n")

    # 初始化提取器
    print("正在加载模型（首次加载需要1-2分钟）...")
    extractor = TechnologyExtractor()

    # 统计信息
    total_technologies = 0
    success_count = 0
    error_count = 0

    # 处理每个PDF
    for pdf_file in tqdm(pdf_files, desc="处理进度"):
        try:
            logger.info(f"开始处理: {pdf_file.name}")

            # 提取技术信息
            technologies = extractor.extract_from_pdf(str(pdf_file))

            # 保存到数据库
            saved_count = 0
            for tech_data in technologies:
                result = save_technology(tech_data)
                if result:
                    saved_count += 1

            total_technologies += saved_count
            success_count += 1

            logger.info(
                f"处理完成: {pdf_file.name}, "
                f"提取 {len(technologies)} 个技术, "
                f"保存 {saved_count} 条记录"
            )

        except Exception as e:
            error_count += 1
            logger.error(f"处理失败: {pdf_file.name} - {e}")
            print(f"\n错误: {pdf_file.name} 处理失败 - {e}\n")

    # 打印总结
    print("\n" + "=" * 60)
    print("处理完成！")
    print("=" * 60)
    print(f"总文件数: {len(pdf_files)}")
    print(f"成功: {success_count}")
    print(f"失败: {error_count}")
    print(f"提取技术总数: {total_technologies}")
    print("=" * 60)

    logger.info(
        f"批量处理完成: 总{len(pdf_files)}个文件, "
        f"成功{success_count}个, 失败{error_count}个, "
        f"提取{total_technologies}个技术"
    )


if __name__ == "__main__":
    try:
        process_all_pdfs()
    except KeyboardInterrupt:
        print("\n\n用户中断")
        logger.warning("用户中断批量处理")
    except Exception as e:
        print(f"\n\n发生错误: {e}")
        logger.error(f"批量处理异常: {e}")
        sys.exit(1)
