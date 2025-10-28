"""
配置管理模块
使用Pydantic Settings管理环境变量和配置
"""
from pathlib import Path
from typing import Literal, Optional

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """应用配置"""

    # LLM配置
    llm_mode: Literal["local", "api"] = Field(
        default="local", description="LLM运行模式(local/api)"
    )
    model_path: str = Field(
        default="/root/autodl-tmp/models/Qwen2.5-14B-Instruct",
        description="模型路径"
    )
    llm_port: int = Field(default=8000, description="LLM服务端口")
    temperature: float = Field(default=0.1, description="生成温度")
    max_tokens: int = Field(default=3000, description="最大生成token数")
    llm_api_base: Optional[str] = Field(
        default=None, description="外部LLM API Base URL"
    )
    llm_api_key: Optional[str] = Field(
        default=None, description="外部LLM API访问密钥"
    )
    llm_api_model: Optional[str] = Field(
        default=None, description="外部LLM API模型名称"
    )
    llm_api_endpoint: str = Field(
        default="/v1/chat/completions", description="外部LLM API接口路径"
    )
    llm_api_timeout: int = Field(
        default=120, description="外部LLM API请求超时时间（秒）"
    )
    llm_api_headers: Optional[str] = Field(
        default=None, description="外部LLM API额外HTTP头(JSON字符串)"
    )

    # Web配置
    web_port: int = Field(default=8080, description="Web服务端口")
    host: str = Field(default="0.0.0.0", description="服务监听地址")

    # 数据库配置
    database_url: str = Field(
        default="sqlite:///co2_technologies.db",
        description="数据库URL"
    )

    # 路径配置
    papers_dir: str = Field(default="papers", description="PDF文件目录")
    output_dir: str = Field(default="output", description="导出文件目录")
    logs_dir: str = Field(default="logs", description="日志目录")

    # 文本处理参数
    chunk_size: int = Field(default=4000, description="文本分块大小")
    chunk_overlap: int = Field(default=200, description="分块重叠大小")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # 自动创建必要的目录
        self._create_directories()

    def _create_directories(self):
        """创建必要的目录"""
        for dir_path in [self.papers_dir, self.output_dir, self.logs_dir]:
            Path(dir_path).mkdir(parents=True, exist_ok=True)

    @property
    def database_path(self) -> Path:
        """获取数据库文件路径"""
        if self.database_url.startswith("sqlite:///"):
            db_file = self.database_url.replace("sqlite:///", "")
            return Path(db_file)
        return None


# 全局配置实例
settings = Settings()
