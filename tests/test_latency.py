from __future__ import annotations

import pytest

from voice_agent.cli import main
from voice_agent.latency import parse_turns, summarize

# Đúng dạng dòng log Pipecat thật (phiên 4c12fc5b), rút gọn phần tên module nguồn.
P = " | DEBUG    | pipecat.x:f:1 - "
LOG = "\n".join(
    [
        "2026-12-12 22:29:34.190" + P + "GroqSTTService#0 TTFB: 1.782s",
        "2026-12-12 22:29:34.191" + P + "Transcription: [deadline nộp bài, la bậy giờ]",
        "2026-12-12 22:29:34.195" + P + "LLMUserAggregator#0: User stopped speaking (strategy: T)",
        "2026-12-12 22:29:36.245" + P + "Bot started speaking",
        "WARNING:piper_tts.phoneme_ids:Missing phoneme from id map: 6",
        "2026-12-12 22:30:16.431" + P + "LLMUserAggregator#0: User stopped speaking (strategy: T)",
        "2026-12-12 22:30:17.305" + P + "Bot started speaking",
    ]
)


def test_parse_turns_pairs_stop_and_bot_start():
    turns = parse_turns(LOG.splitlines())
    assert len(turns) == 2
    assert turns[0].text == "deadline nộp bài, la bậy giờ"
    assert turns[0].system_s == pytest.approx(2.05)
    assert turns[0].stt_s == pytest.approx(1.782)
    assert turns[0].perceived(0.2) == pytest.approx(2.05 + 1.782 + 0.2)
    assert turns[1].stt_s is None and turns[1].perceived(0.2) is None


def test_summarize_mean_and_p90():
    mean, p90 = summarize([1.0, 2.0, 3.0, 4.0, 10.0])
    assert mean == pytest.approx(4.0)
    assert p90 == 10.0
    with pytest.raises(ValueError):
        summarize([])


def test_latency_command_reads_glob(tmp_path, monkeypatch, capsys):
    (tmp_path / "run-abc.log").write_text(LOG, encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    assert main(["latency", "run-*.log", "--vad", "0.2"]) == 0
    out = capsys.readouterr().out
    assert "TB 1.46s" in out  # (2.05 + 0.874) / 2
    assert "Ước tính" in out and "TB 4.03s" in out


def test_latency_command_without_turns(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert main(["latency", "khong-co.log", "--vad", "0.2"]) == 1
