"""
可插拔 AI 服务
- AI_PROVIDER=deepseek  → 使用 DeepSeek API（中国大陆可直接访问）
- AI_PROVIDER=anthropic → 使用 Claude API（需境外网络）
DeepSeek 兼容 OpenAI SDK 格式，切换成本极低。
"""
import json
from typing import AsyncGenerator

from app.core.config import settings

DEEPSEEK_BASE_URL = "https://api.deepseek.com"
DEEPSEEK_MODEL = "deepseek-chat"
ANTHROPIC_MODEL = "claude-sonnet-4-6"

CARE_LEVEL_LABELS = {0: "自理", 1: "轻度失能", 2: "中度失能", 3: "重度失能", 4: "失智"}

SYSTEM_PROMPT_TEMPLATE = """你是一位专业的养老照护AI助手，服务于家属和老人。
请基于以下老人的真实健康数据回答问题。

【老人基本信息】
姓名：{name}，年龄：{age}岁，护理等级：{care_level_label}

【近期体征（最新记录）】
{health_summary}

【当前用药】
{medication_summary}

【近期诊断】
{diagnosis_summary}

【回答原则】
- 语言通俗易懂，适合家属和老人阅读
- 如发现体征异常，明确提示需告知医护人员
- 不提供具体处方或诊断结论
- 回答简洁，重点突出，不超过400字
- 用药安全问题需特别谨慎，提示查阅说明书或咨询医生
"""


def _build_system_prompt(resident_context: dict) -> str:
    health = resident_context.get("health", {})
    meds = resident_context.get("medications", [])
    diagnoses = resident_context.get("diagnoses", [])

    health_summary = (
        f"血压 {health.get('bp_systolic')}/{health.get('bp_diastolic')} mmHg，"
        f"心率 {health.get('heart_rate')} bpm，"
        f"体温 {health.get('temperature')}°C，"
        f"血糖 {health.get('blood_sugar')} mmol/L"
        if health
        else "暂无体征记录"
    )

    med_summary = (
        "、".join([f"{m['drug_name']} {m.get('dosage', '')} {m.get('frequency', '')}" for m in meds[:5]])
        if meds
        else "暂无用药记录"
    )

    diag_summary = (
        "；".join([d.get("description", "") for d in diagnoses[:3]])
        if diagnoses
        else "暂无诊断记录"
    )

    return SYSTEM_PROMPT_TEMPLATE.format(
        name=resident_context.get("name", ""),
        age=resident_context.get("age", ""),
        care_level_label=CARE_LEVEL_LABELS.get(resident_context.get("care_level", 0), "未知"),
        health_summary=health_summary,
        medication_summary=med_summary,
        diagnosis_summary=diag_summary,
    )


async def stream_response(messages: list, resident_context: dict) -> AsyncGenerator[str, None]:
    system_prompt = _build_system_prompt(resident_context)

    if settings.AI_PROVIDER == "anthropic":
        async for chunk in _stream_anthropic(messages, system_prompt):
            yield chunk
    else:
        async for chunk in _stream_deepseek(messages, system_prompt):
            yield chunk


async def _stream_deepseek(messages: list, system_prompt: str) -> AsyncGenerator[str, None]:
    from openai import AsyncOpenAI

    client = AsyncOpenAI(api_key=settings.DEEPSEEK_API_KEY, base_url=DEEPSEEK_BASE_URL)
    full_messages = [{"role": "system", "content": system_prompt}] + messages

    async with client.chat.completions.create(
        model=DEEPSEEK_MODEL,
        messages=full_messages,
        stream=True,
        max_tokens=1024,
    ) as stream:
        async for chunk in stream:
            delta = chunk.choices[0].delta
            if delta.content:
                yield delta.content


async def _stream_anthropic(messages: list, system_prompt: str) -> AsyncGenerator[str, None]:
    import anthropic

    client = anthropic.AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)

    async with client.messages.stream(
        model=ANTHROPIC_MODEL,
        max_tokens=1024,
        system=system_prompt,
        messages=messages,
    ) as stream:
        async for text in stream.text_stream:
            yield text
