"""Tool (function calling) mà LLM được phép gọi.

Logic tool viết thuần Python (``search_knowledge``) để test offline; phần adapter
cho Pipecat (``knowledge_tool_schema`` + ``make_knowledge_handler``) chỉ là lớp mỏng.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

from loguru import logger

from .config import AgentConfig
from .knowledge import KnowledgeBase

SEARCH_KNOWLEDGE = "search_knowledge"
GET_CURRENT_TIME = "get_current_time"

# Giờ Việt Nam cố định UTC+7 (không có giờ mùa hè), không cần gói tzdata trên Windows.
VN_TZ = timezone(timedelta(hours=7), "GMT+7")
WEEKDAYS_VI = ("thứ Hai", "thứ Ba", "thứ Tư", "thứ Năm", "thứ Sáu", "thứ Bảy", "Chủ nhật")


def search_knowledge(kb: KnowledgeBase, cfg: AgentConfig, query: str) -> dict[str, Any]:
    """Kết quả trả cho LLM. Luôn có ``found``; khi found=false không có dữ liệu để bịa."""
    query = (query or "").strip()
    if not query:
        return {"found": False, "reason": "empty_query", "results": []}
    hits = kb.search(query, top_k=cfg.kb_top_k, min_score=cfg.kb_min_score)
    return {
        "found": bool(hits),
        "query": query,
        "results": [h.as_dict() for h in hits],
    }


def knowledge_tool_schema():
    from pipecat.adapters.llm.schemas.function_schema import FunctionSchema

    return FunctionSchema(
        name=SEARCH_KNOWLEDGE,
        description=(
            "Tìm câu trả lời trong tài liệu nội bộ. Gọi tool này cho mọi câu hỏi kiến thức "
            "trước khi trả lời."
        ),
        properties={
            "query": {
                "type": "string",
                "description": (
                    "Câu hỏi của người dùng, giữ gần nguyên văn, chỉ sửa từ nghe nhầm. "
                    "Không thêm tên lab hay chữ 'Lab Day 26'."
                ),
            }
        },
        required=["query"],
    )


def make_knowledge_handler(kb: KnowledgeBase, cfg: AgentConfig):
    async def handler(params) -> None:
        query = str(params.arguments.get("query", ""))
        result = search_knowledge(kb, cfg, query)
        logger.info(
            "tool={} query={!r} found={} top_score={}",
            SEARCH_KNOWLEDGE,
            query,
            result["found"],
            result["results"][0]["score"] if result["results"] else None,
        )
        await params.result_callback(result)

    return handler


def get_current_time(now: datetime | None = None) -> dict[str, Any]:
    """Ngày giờ hiện tại theo giờ Việt Nam, viết sẵn dạng đọc được cho TTS.

    Nhận ``now`` làm tham số để test offline mà không phụ thuộc đồng hồ thật.
    """
    now = (now or datetime.now(VN_TZ)).astimezone(VN_TZ)
    # LLM hay so sánh giờ sai ("22 giờ 41 đã quá 23 giờ 59"), nên code tính sẵn thời gian còn lại
    # đến 23 giờ 59 hôm nay — mốc hạn nộp trong tài liệu.
    left = now.replace(hour=23, minute=59, second=0, microsecond=0) - now
    minutes_left = max(0, int(left.total_seconds() // 60))
    return {
        "weekday": WEEKDAYS_VI[now.weekday()],
        "date": f"ngày {now.day} tháng {now.month} năm {now.year}",
        "time": f"{now.hour} giờ {now.minute:02d} phút",
        "timezone": "giờ Việt Nam, GMT+7",
        "time_left_until_23_59_today": f"{minutes_left // 60} giờ {minutes_left % 60} phút",
    }


def time_tool_schema():
    from pipecat.adapters.llm.schemas.function_schema import FunctionSchema

    return FunctionSchema(
        name=GET_CURRENT_TIME,
        description=(
            "Lấy thứ, ngày và giờ hiện tại theo giờ Việt Nam. Gọi khi người dùng hỏi hôm nay, "
            "bây giờ, mấy giờ rồi, hoặc cần biết thời điểm hiện tại để so với hạn nộp bài. "
            "Kết quả có sẵn time_left_until_23_59_today: dùng trường này, không tự tính."
        ),
        properties={},
        required=[],
    )


def make_time_handler():
    async def handler(params) -> None:
        result = get_current_time()
        logger.info("tool={} result={}", GET_CURRENT_TIME, result)
        await params.result_callback(result)

    return handler
