"""
LLM服务模块
支持本地vLLM和外部API两种信息提取模式
"""
from typing import Optional, List, Dict
import json

import httpx
from loguru import logger

try:
    from vllm import LLM, SamplingParams
except ImportError:  # pragma: no cover - 在仅API模式下允许缺少vLLM依赖
    LLM = None
    SamplingParams = None

from ..config import settings


class LLMService:
    """LLM服务单例类"""

    _instance = None
    _llm = None
    _client: Optional[httpx.Client] = None

    def __new__(cls):
        """单例模式"""
        if cls._instance is None:
            cls._instance = super(LLMService, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        """初始化LLM服务"""
        self.mode = settings.llm_mode.lower()

        if self.mode == "local":
            if self._llm is None:
                self._initialize_model()
        elif self.mode == "api":
            if self._client is None:
                self._initialize_client()
        else:
            raise ValueError(f"不支持的LLM模式: {settings.llm_mode}")

    def _initialize_model(self):
        """初始化模型"""
        if LLM is None or SamplingParams is None:
            raise ImportError("vLLM未安装，无法使用本地模式。请切换到API模式或安装vLLM。")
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

    def _initialize_client(self) -> None:
        """初始化外部API客户端"""
        if not settings.llm_api_base:
            raise ValueError("llm_api_base 未配置，无法使用API模式")
        if not settings.llm_api_model:
            raise ValueError("llm_api_model 未配置，无法使用API模式")

        base_url = settings.llm_api_base.rstrip("/")
        headers = {"Content-Type": "application/json"}

        if settings.llm_api_key:
            headers["Authorization"] = f"Bearer {settings.llm_api_key}"

        if settings.llm_api_headers:
            try:
                extra_headers = json.loads(settings.llm_api_headers)
                if isinstance(extra_headers, dict):
                    headers.update({str(k): str(v) for k, v in extra_headers.items()})
                else:
                    logger.warning("llm_api_headers 不是JSON对象，已忽略")
            except json.JSONDecodeError:
                logger.warning("llm_api_headers 解析失败，已忽略额外HTTP头")

        timeout = httpx.Timeout(settings.llm_api_timeout)
        self._client = httpx.Client(
            base_url=base_url,
            headers=headers,
            timeout=timeout,
        )
        logger.info("外部LLM API客户端初始化完成")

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

            if self.mode == "api":
                messages = [{"role": "user", "content": prompt}]
                return self._generate_via_api(messages, temp, max_tok, stop)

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
            temp = temperature if temperature is not None else settings.temperature
            max_tok = max_tokens if max_tokens is not None else settings.max_tokens

            if self.mode == "api":
                return self._generate_via_api(messages, temp, max_tok)

            # 构建Qwen2.5的Chat Prompt
            prompt = self._format_chat_prompt(messages)

            # 调用生成
            return self.generate(
                prompt=prompt,
                temperature=temp,
                max_tokens=max_tok,
            )

        except Exception as e:
            logger.error(f"Chat格式生成失败: {e}")
            raise

    def _generate_via_api(
        self,
        messages: List[Dict[str, str]],
        temperature: float,
        max_tokens: int,
        stop: Optional[List[str]] = None,
    ) -> str:
        """调用外部LLM API生成响应"""
        if self._client is None:
            raise RuntimeError("API客户端未初始化")

        payload = {
            "model": settings.llm_api_model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        if stop:
            payload["stop"] = stop

        try:
            response = self._client.post(settings.llm_api_endpoint, json=payload)
            response.raise_for_status()
        except httpx.HTTPError as exc:
            logger.error(f"LLM API请求失败: {exc}")
            raise

        data = response.json()

        # 兼容OpenAI/兼容接口
        choices = data.get("choices") if isinstance(data, dict) else None
        if choices:
            first_choice = choices[0] if choices else None
            if not first_choice:
                raise ValueError("LLM API响应中缺少choices")

            message = first_choice.get("message") if isinstance(first_choice, dict) else None
            if message and isinstance(message, dict):
                content = message.get("content")
                if content is not None:
                    logger.info(f"API生成完成: {len(content)}字符")
                    return content

            # 兼容文本补全格式
            text = first_choice.get("text") if isinstance(first_choice, dict) else None
            if text is not None:
                logger.info(f"API生成完成: {len(text)}字符")
                return text

        logger.error(f"无法解析LLM API响应: {data}")
        raise ValueError("LLM API响应格式不受支持")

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
        从响应中提取JSON并清洗无效字段（增强版）

        Args:
            response: LLM响应文本

        Returns:
            解析后的JSON对象，失败返回None
        """
        # 导入JSON修复工具
        from .json_fixer import JSONFixer

        try:
            # 使用增强的JSON提取和修复
            data = JSONFixer.extract_and_fix(response)

            if data:
                # 验证JSON结构
                if JSONFixer.validate_technology_json(data):
                    return self._clean_json_data(data)
                else:
                    logger.warning("JSON结构验证失败")
                    return None
            else:
                logger.error("JSON提取失败")
                return None

        except Exception as e:
            logger.error(f"JSON提取异常: {e}")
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
