"""
LLM服务模块
使用vLLM加载和运行Qwen2.5-14B模型
"""
from typing import Optional, List, Dict
import json

from vllm import LLM, SamplingParams
from loguru import logger

from ..config import settings


class LLMService:
    """LLM服务单例类"""

    _instance = None
    _llm = None

    def __new__(cls):
        """单例模式"""
        if cls._instance is None:
            cls._instance = super(LLMService, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        """初始化LLM服务"""
        if self._llm is None:
            self._initialize_model()

    def _initialize_model(self):
        """初始化模型"""
        try:
            logger.info(f"正在加载模型: {settings.model_path}")

            self._llm = LLM(
                model=settings.model_path,
                tensor_parallel_size=1,
                gpu_memory_utilization=0.90,  # 0.90既能充分利用显存又能稳定运行
                max_model_len=6144,  # 6144平衡性能和显存,适合处理长文本
                trust_remote_code=True,
                enforce_eager=True,  # 保留eager模式节省显存
            )

            logger.info("模型加载成功")

        except Exception as e:
            logger.error(f"模型加载失败: {e}")
            raise

    def generate(
        self,
        prompt: str,
        temperature: float = None,
        max_tokens: int = None,
        stop: List[str] = None,
    ) -> str:
        """
        生成文本

        Args:
            prompt: 输入Prompt
            temperature: 生成温度
            max_tokens: 最大生成token数
            stop: 停止词列表

        Returns:
            生成的文本
        """
        try:
            # 使用配置或自定义参数
            temp = temperature if temperature is not None else settings.temperature
            max_tok = max_tokens if max_tokens is not None else settings.max_tokens

            # 采样参数
            sampling_params = SamplingParams(
                temperature=temp,
                max_tokens=max_tok,
                stop=stop,
            )

            # 生成
            outputs = self._llm.generate([prompt], sampling_params)

            # 提取生成文本
            generated_text = outputs[0].outputs[0].text

            logger.info(f"生成完成: {len(generated_text)}字符")
            return generated_text

        except Exception as e:
            logger.error(f"生成失败: {e}")
            raise

    def generate_with_chat_format(
        self,
        messages: List[Dict[str, str]],
        temperature: float = None,
        max_tokens: int = None,
    ) -> str:
        """
        使用Chat格式生成（适配Qwen2.5的对话格式）

        Args:
            messages: 消息列表，格式: [{"role": "system/user/assistant", "content": "..."}]
            temperature: 生成温度
            max_tokens: 最大生成token数

        Returns:
            生成的文本
        """
        try:
            # 构建Qwen2.5的Chat Prompt
            prompt = self._format_chat_prompt(messages)

            # 调用生成
            return self.generate(
                prompt=prompt,
                temperature=temperature,
                max_tokens=max_tokens,
            )

        except Exception as e:
            logger.error(f"Chat格式生成失败: {e}")
            raise

    def _format_chat_prompt(self, messages: List[Dict[str, str]]) -> str:
        """
        格式化Chat Prompt（Qwen2.5格式）

        Args:
            messages: 消息列表

        Returns:
            格式化后的Prompt
        """
        prompt_parts = []

        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")

            if role == "system":
                prompt_parts.append(f"<|im_start|>system\n{content}<|im_end|>")
            elif role == "user":
                prompt_parts.append(f"<|im_start|>user\n{content}<|im_end|>")
            elif role == "assistant":
                prompt_parts.append(f"<|im_start|>assistant\n{content}<|im_end|>")

        # 添加assistant标记等待生成
        prompt_parts.append("<|im_start|>assistant\n")

        return "\n".join(prompt_parts)

    def extract_json_from_response(self, response: str) -> Optional[Dict]:
        """
        从响应中提取JSON并清洗无效字段

        Args:
            response: LLM响应文本

        Returns:
            解析后的JSON对象，失败返回None
        """
        try:
            # 尝试直接解析
            data = json.loads(response)
            return self._clean_json_data(data)
        except json.JSONDecodeError:
            # 尝试提取JSON块
            try:
                # 查找JSON标记
                start_markers = ["{", "```json\n{", "```\n{"]
                end_markers = ["}", "}\n```"]

                json_str = response
                for marker in start_markers:
                    if marker in response:
                        json_str = response[response.find(marker):]
                        break

                for marker in end_markers:
                    if marker in json_str:
                        json_str = json_str[:json_str.find(marker) + 1]
                        break

                data = json.loads(json_str)
                return self._clean_json_data(data)

            except Exception as e:
                logger.error(f"JSON提取失败: {e}")
                return None

    def _clean_json_data(self, data: Dict) -> Dict:
        """
        清洗JSON数据，移除无效字段

        Args:
            data: 原始JSON数据

        Returns:
            清洗后的JSON数据
        """
        if "technologies" not in data:
            return data

        cleaned_technologies = []
        for tech in data["technologies"]:
            # 移除包含"====="的键（这些是注释分隔符）
            cleaned_tech = {
                k: v for k, v in tech.items()
                if not ("====" in k or k.startswith("_"))
            }
            cleaned_technologies.append(cleaned_tech)

        data["technologies"] = cleaned_technologies
        return data


# 全局LLM服务实例
_llm_service = None


def get_llm_service() -> LLMService:
    """
    获取LLM服务实例（单例）

    Returns:
        LLMService实例
    """
    global _llm_service
    if _llm_service is None:
        _llm_service = LLMService()
    return _llm_service
