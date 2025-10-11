"""
数据清洗脚本
功能：
1. 去除重复记录
2. 标准化分类
3. 合并同名技术的不同字段
4. 生成清洗报告
"""
import sqlite3
import json
from datetime import datetime
from loguru import logger

# 分类标准化映射表
CATEGORY_MAPPING = {
    # CO2化学转化系列
    'CO2化学转化': 'CO2化学转化',
    '化学转化': 'CO2化学转化',
    'CO2转化': 'CO2化学转化',
    '催化转化': 'CO2化学转化',
    '催化': 'CO2化学转化',

    # 电催化系列
    '电催化': '电催化还原',
    '电催化转化法': '电催化还原',
    '电解': '电催化还原',
    '电化学还原': '电催化还原',
    '电化学方法': '电催化还原',

    # 加氢系列
    '加氢': '催化加氢',
    '加氢转化': '催化加氢',
    '催化氢化': '催化加氢',
    '催化加氢': '催化加氢',
    '加氢技术': '催化加氢',

    # 光催化系列
    '光催化': '光催化转化',
    '光催化转化法': '光催化转化',
    '光化学转化': '光催化转化',

    # 其他
    '生物转化': '生物转化',
    '热催化转化法': '热催化转化',
    '化学链气化': '化学链',
    '化学链': '化学链',
    'CO2矿碳化': '矿化固定',
    '化学吸收': '化学吸收',
    '等离子体转化': '等离子体转化',

    # C1/C2产物分类
    'C1': '催化加氢',
    'C2': 'CO2化学转化',
}


class DataCleaner:
    """数据清洗器"""

    def __init__(self, db_path='co2_technologies.db'):
        self.db_path = db_path
        self.conn = None
        self.stats = {
            'original_count': 0,
            'duplicates_removed': 0,
            'records_merged': 0,
            'categories_standardized': 0,
            'final_count': 0
        }

    def connect(self):
        """连接数据库"""
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        logger.info(f"已连接数据库: {self.db_path}")

    def close(self):
        """关闭数据库连接"""
        if self.conn:
            self.conn.close()
            logger.info("数据库连接已关闭")

    def backup_database(self):
        """备份原始数据库"""
        import shutil
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = f"{self.db_path}.backup_{timestamp}"
        shutil.copy2(self.db_path, backup_path)
        logger.info(f"数据库已备份至: {backup_path}")
        return backup_path

    def get_statistics(self):
        """获取当前统计信息"""
        cursor = self.conn.cursor()

        # 总记录数
        total = cursor.execute("SELECT COUNT(*) FROM technologies").fetchone()[0]

        # 完全重复
        duplicates = cursor.execute("""
            SELECT COUNT(*) FROM (
                SELECT name, category, chemical_equation, COUNT(*) as cnt
                FROM technologies
                GROUP BY name, category, chemical_equation
                HAVING cnt > 1
            )
        """).fetchone()[0]

        # 名称重复
        name_dups = cursor.execute("""
            SELECT COUNT(*) FROM (
                SELECT name, COUNT(*) as cnt
                FROM technologies
                GROUP BY name
                HAVING cnt > 1
            )
        """).fetchone()[0]

        return {
            'total': total,
            'exact_duplicates': duplicates,
            'name_duplicates': name_dups
        }

    def remove_exact_duplicates(self):
        """删除完全重复的记录（保留最早的一条）"""
        logger.info("开始删除完全重复的记录...")

        cursor = self.conn.cursor()

        # 查找重复记录
        cursor.execute("""
            DELETE FROM technologies
            WHERE id NOT IN (
                SELECT MIN(id)
                FROM technologies
                GROUP BY name, category, chemical_equation
            )
        """)

        removed = cursor.rowcount
        self.conn.commit()

        self.stats['duplicates_removed'] = removed
        logger.info(f"删除了 {removed} 条完全重复的记录")

        return removed

    def standardize_categories(self):
        """标准化分类名称"""
        logger.info("开始标准化分类...")

        cursor = self.conn.cursor()
        updated = 0

        for old_cat, new_cat in CATEGORY_MAPPING.items():
            if old_cat != new_cat:
                cursor.execute("""
                    UPDATE technologies
                    SET category = ?
                    WHERE category = ?
                """, (new_cat, old_cat))

                count = cursor.rowcount
                if count > 0:
                    updated += count
                    logger.info(f"  {old_cat} -> {new_cat}: {count} 条")

        self.conn.commit()

        self.stats['categories_standardized'] = updated
        logger.info(f"共标准化了 {updated} 条记录的分类")

        return updated

    def merge_similar_records(self):
        """
        合并相似记录（名称相同但其他字段不同）
        策略：保留字段最完整的记录，删除其他
        """
        logger.info("开始合并相似记录...")

        cursor = self.conn.cursor()

        # 查找名称重复的记录组
        cursor.execute("""
            SELECT name, COUNT(*) as cnt
            FROM technologies
            GROUP BY name
            HAVING cnt > 1
        """)

        duplicate_names = cursor.fetchall()
        merged = 0

        for row in duplicate_names:
            name = row['name']

            # 获取该名称的所有记录，按字段完整度排序
            cursor.execute("""
                SELECT id,
                    (CASE WHEN description IS NOT NULL AND description != '' THEN 1 ELSE 0 END +
                     CASE WHEN application_scenario IS NOT NULL AND application_scenario != '' THEN 1 ELSE 0 END +
                     CASE WHEN research_status IS NOT NULL AND research_status != '' THEN 1 ELSE 0 END +
                     CASE WHEN technical_challenges IS NOT NULL AND technical_challenges != '' THEN 1 ELSE 0 END +
                     CASE WHEN trl IS NOT NULL THEN 1 ELSE 0 END) as completeness
                FROM technologies
                WHERE name = ?
                ORDER BY completeness DESC, id ASC
            """, (name,))

            records = cursor.fetchall()

            if len(records) > 1:
                # 保留第一条（最完整的），删除其他
                keep_id = records[0]['id']
                delete_ids = [r['id'] for r in records[1:]]

                placeholders = ','.join('?' * len(delete_ids))
                cursor.execute(f"""
                    DELETE FROM technologies
                    WHERE id IN ({placeholders})
                """, delete_ids)

                merged += len(delete_ids)
                logger.info(f"  合并 '{name}': 保留ID {keep_id}, 删除 {len(delete_ids)} 条")

        self.conn.commit()

        self.stats['records_merged'] = merged
        logger.info(f"共合并了 {merged} 条相似记录")

        return merged

    def clean_all(self):
        """执行完整的数据清洗流程"""
        logger.info("=" * 80)
        logger.info("开始数据清洗流程")
        logger.info("=" * 80)

        # 1. 连接数据库
        self.connect()

        # 2. 备份
        backup_path = self.backup_database()

        # 3. 获取初始统计
        initial_stats = self.get_statistics()
        self.stats['original_count'] = initial_stats['total']
        logger.info(f"\n初始状态:")
        logger.info(f"  总记录数: {initial_stats['total']}")
        logger.info(f"  完全重复: {initial_stats['exact_duplicates']}")
        logger.info(f"  名称重复: {initial_stats['name_duplicates']}")

        # 4. 删除完全重复
        logger.info("\n" + "-" * 80)
        self.remove_exact_duplicates()

        # 5. 标准化分类
        logger.info("\n" + "-" * 80)
        self.standardize_categories()

        # 6. 合并相似记录
        logger.info("\n" + "-" * 80)
        self.merge_similar_records()

        # 7. 获取最终统计
        final_stats = self.get_statistics()
        self.stats['final_count'] = final_stats['total']

        logger.info("\n" + "=" * 80)
        logger.info("数据清洗完成")
        logger.info("=" * 80)
        logger.info(f"\n清洗结果:")
        logger.info(f"  原始记录数: {self.stats['original_count']}")
        logger.info(f"  删除重复: {self.stats['duplicates_removed']}")
        logger.info(f"  合并记录: {self.stats['records_merged']}")
        logger.info(f"  标准化分类: {self.stats['categories_standardized']}")
        logger.info(f"  最终记录数: {self.stats['final_count']}")
        logger.info(f"  减少: {self.stats['original_count'] - self.stats['final_count']} 条")
        logger.info(f"  保留率: {self.stats['final_count']/self.stats['original_count']*100:.1f}%")

        # 8. 生成报告
        self.generate_report()

        # 9. 关闭连接
        self.close()

        return self.stats

    def generate_report(self):
        """生成清洗报告"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = f"output/data_cleaning_report_{timestamp}.json"

        cursor = self.conn.cursor()

        # 获取清洗后的分类统计
        cursor.execute("""
            SELECT category, COUNT(*) as count
            FROM technologies
            GROUP BY category
            ORDER BY count DESC
        """)

        category_stats = {row['category']: row['count'] for row in cursor.fetchall()}

        report = {
            'timestamp': timestamp,
            'statistics': self.stats,
            'category_distribution': category_stats,
            'category_mapping': CATEGORY_MAPPING
        }

        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)

        logger.info(f"\n清洗报告已保存至: {report_file}")


if __name__ == "__main__":
    # 配置日志
    logger.add(
        "logs/data_cleaning.log",
        rotation="10 MB",
        retention="7 days",
        level="INFO"
    )

    # 执行清洗
    cleaner = DataCleaner()
    try:
        stats = cleaner.clean_all()
        print("\n✅ 数据清洗成功完成！")
        print(f"原始: {stats['original_count']} 条 → 清洗后: {stats['final_count']} 条")
    except Exception as e:
        logger.error(f"数据清洗失败: {e}")
        print(f"\n❌ 数据清洗失败: {e}")
        raise
