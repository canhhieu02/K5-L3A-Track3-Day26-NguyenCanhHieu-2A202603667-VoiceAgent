from __future__ import annotations

import pytest
from pipecat.frames.frames import TextFrame, TranscriptionFrame
from pipecat.tests.utils import run_test

from voice_agent.stt_filter import (
    HallucinationFilter,
    clean_transcription,
    is_stt_hallucination,
)

PROMPT = "Hỏi đáp về quy chế lab Day 26 Voice Agent: deadline nộp bài, repo GitHub."


@pytest.mark.parametrize(
    "text",
    [  # Câu ảo thật trong transcript của lab.
        "Hãy subscribe cho kênh Ghiền Mì Gõ Để không bỏ lỡ những video hấp dẫn",
        "Hãy subscribe cho kênh La La School Để không bỏ lỡ những video hấp dẫn",
        "Cảm ơn các bạn đã theo dõi và hẹn gặp lại.",
        "Hỏi đáp về quy chế lạc của mình.",
    ],
)
def test_real_hallucinations_are_dropped(text):
    assert is_stt_hallucination(text, PROMPT)


@pytest.mark.parametrize(
    "text",
    [  # Câu hỏi thật, kể cả khi STT nghe sai, phải được giữ.
        "deadline nộp bài, la bậy giờ",
        "Video demo kênh quay những gì?",
        "Thế nên phải thử mấy cậu hình.",
        "Dạ vang hôm nay là bao nhiêu?",
        "Hỏi đáp thì nộp bài ở đâu?",
        "",
    ],
)
def test_real_questions_are_kept(text):
    assert not is_stt_hallucination(text, PROMPT)


def test_prompt_echo_before_a_real_question_is_stripped_not_dropped():
    """Phiên fb06f902: Whisper dán đầu STT_PROMPT trước câu hỏi thật."""
    text = "Hỏi đáp về quy chế lab Diz lại hôm nay là mấy giờ?"
    assert clean_transcription(text, PROMPT) == "Diz lại hôm nay là mấy giờ?"


def test_prompt_echo_needs_a_prompt():
    assert not is_stt_hallucination("Hỏi đáp về quy chế lạc của mình.", "")


async def test_filter_drops_only_hallucinated_transcriptions():
    frames = [
        TranscriptionFrame("Hãy subscribe cho kênh Ghiền Mì Gõ", "u", "t"),
        TranscriptionFrame("Deadline nộp bài là mấy giờ?", "u", "t"),
        TextFrame("subscribe"),  # không phải transcription thì cho qua
        TranscriptionFrame("Hỏi đáp về quy chế lab Diz lại hôm nay là mấy giờ?", "u", "t"),
    ]
    (down, _up) = await run_test(
        HallucinationFilter(PROMPT),
        frames_to_send=frames,
        expected_down_frames=[TranscriptionFrame, TextFrame, TranscriptionFrame],
    )
    assert down[0].text == "Deadline nộp bài là mấy giờ?"
    assert down[2].text == "Diz lại hôm nay là mấy giờ?"
