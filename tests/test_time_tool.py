from __future__ import annotations

from datetime import UTC, datetime

from voice_agent.config import load_config
from voice_agent.prompts import build_system_prompt
from voice_agent.tools import GET_CURRENT_TIME, VN_TZ, get_current_time


def test_get_current_time_is_readable_for_tts():
    out = get_current_time(datetime(2026, 12, 12, 9, 5, tzinfo=VN_TZ))  # 12/12/2026 là thứ Bảy
    assert out["weekday"] == "thứ Bảy"
    assert out["date"] == "ngày 12 tháng 12 năm 2026"
    assert out["time"] == "9 giờ 05 phút"


def test_get_current_time_converts_to_vietnam_time():
    # 17:30 UTC ngày 13/12 (Chủ nhật) = 0:30 sáng thứ Hai 14/12 ở Việt Nam.
    out = get_current_time(datetime(2026, 12, 13, 17, 30, tzinfo=UTC))
    assert out["weekday"] == "thứ Hai"
    assert out["date"] == "ngày 14 tháng 12 năm 2026"
    assert out["time"] == "0 giờ 30 phút"


def test_default_uses_real_clock():
    out = get_current_time()
    assert set(out) == {"weekday", "date", "time", "timezone", "time_left_until_23_59_today"}


def test_time_left_until_deadline_is_computed_in_code():
    """Lỗi thật: LLM kết luận "đã quá hạn" lúc 22 giờ 41. Code tính sẵn để LLM khỏi so sánh."""
    assert get_current_time(datetime(2026, 12, 12, 22, 41, tzinfo=VN_TZ))[
        "time_left_until_23_59_today"
    ] == "1 giờ 18 phút"
    # Sau 23 giờ 59 thì không âm.
    late = get_current_time(datetime(2026, 12, 12, 23, 59, 30, tzinfo=VN_TZ))
    assert late["time_left_until_23_59_today"] == "0 giờ 0 phút"


def test_prompt_tells_llm_when_to_use_time_tool(base_env):
    prompt = build_system_prompt(load_config(base_env))
    assert GET_CURRENT_TIME in prompt


def test_time_tool_registers_on_llm(base_env):
    from voice_agent.services import build_llm
    from voice_agent.tools import make_time_handler, time_tool_schema

    llm = build_llm(load_config(base_env), "x")
    llm.register_function(GET_CURRENT_TIME, make_time_handler())
    assert llm.has_function(GET_CURRENT_TIME)
    assert time_tool_schema().name == GET_CURRENT_TIME


async def test_time_handler_returns_result():
    from voice_agent.tools import make_time_handler

    captured = {}

    class Params:
        arguments: dict = {}

        @staticmethod
        async def result_callback(result):
            captured.update(result)

    await make_time_handler()(Params())
    assert captured["timezone"] == "giờ Việt Nam, GMT+7"


def test_prompt_keeps_price_and_weather_questions_on_knowledge_tool(base_env):
    """Lỗi thật ở phiên 4c12fc5b: "giá vàng hôm nay" bị LLM gọi nhầm get_current_time."""
    prompt = build_system_prompt(load_config(base_env))
    assert "giá cả, thời tiết" in prompt
    assert "không thêm lời khuyên" in prompt
