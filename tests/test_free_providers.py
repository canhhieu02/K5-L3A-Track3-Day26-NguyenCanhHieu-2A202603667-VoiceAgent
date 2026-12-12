"""Cấu hình miễn phí: Groq (STT + LLM, một key) và Piper (TTS chạy offline, không cần key)."""

from __future__ import annotations

import pytest

from voice_agent.config import DEFAULT_PIPER_VOICE, ConfigError, load_config

FREE_ENV = {
    "LLM_PROVIDER": "groq",
    "STT_PROVIDER": "groq",
    "TTS_PROVIDER": "piper",
    "GROQ_API_KEY": "gsk_test_not_a_real_key",
    "STT_MODEL": "",
    "LLM_MODEL": "",
    "TTS_MODEL": "",
}


@pytest.fixture
def free_env(base_env):
    env = {**base_env, **FREE_ENV}
    env.pop("OPENAI_API_KEY")  # stack miễn phí không cần OpenAI
    return env


def test_free_stack_needs_only_groq_key(free_env):
    cfg = load_config(free_env)
    cfg.validate()
    assert cfg.required_providers() == {"groq", "piper"}
    assert cfg.model_for("stt") == "whisper-large-v3-turbo"
    assert cfg.model_for("llm") == "openai/gpt-oss-120b"


def test_piper_defaults_to_vietnamese_voice(free_env):
    assert load_config(free_env).tts_voice == DEFAULT_PIPER_VOICE
    # TTS_VOICE để trống cũng dùng giọng mặc định của Piper, không dùng "marin" của OpenAI.
    assert load_config({**free_env, "TTS_VOICE": ""}).tts_voice == DEFAULT_PIPER_VOICE


def test_missing_groq_key_is_reported(free_env):
    with pytest.raises(ConfigError, match="GROQ_API_KEY"):
        load_config({**free_env, "GROQ_API_KEY": ""}).validate()


def test_piper_rejects_openai_voice_name(free_env):
    with pytest.raises(ConfigError, match="tên giọng Piper"):
        load_config({**free_env, "TTS_VOICE": "marin"}).validate()


def test_summary_skips_keyless_piper_and_masks_groq_key(free_env):
    summary = load_config(free_env).summary()
    assert "GROQ_API_KEY" in summary
    assert FREE_ENV["GROQ_API_KEY"] not in str(summary)


def test_free_service_factory(free_env, monkeypatch, tmp_path):
    import pipecat.services.piper.tts as piper_tts

    from voice_agent.prompts import build_system_prompt
    from voice_agent.services import build_llm, build_stt, build_tts

    # PiperTTSService tải (~60MB) và nạp model ngay khi khởi tạo: thay bằng bản giả để
    # test chạy offline và nhanh, kể cả trên CI chưa có model trong cache.
    loaded = []
    monkeypatch.setattr(piper_tts, "PIPER_CACHE_DIR", tmp_path)
    monkeypatch.setattr(piper_tts, "download_voice", lambda *a, **k: None)
    monkeypatch.setattr(
        piper_tts.PiperVoice, "load", staticmethod(lambda path, **k: loaded.append(path))
    )

    cfg = load_config({**free_env, "TTS_SPEED": "1.25"})
    assert type(build_stt(cfg)).__name__ == "GroqSTTService"
    llm = build_llm(cfg, build_system_prompt(cfg))
    assert type(llm).__name__ == "GroqLLMService"
    assert llm._settings.reasoning_effort == "low"
    tts = build_tts(cfg)
    assert type(tts).__name__ == "PiperTTSService"
    assert tts._settings.voice == DEFAULT_PIPER_VOICE
    assert tts._settings.length_scale == 0.8  # đọc nhanh hơn 1.25 lần
    assert [p.name for p in loaded] == [f"{DEFAULT_PIPER_VOICE}.onnx"]


def test_check_online_skips_keyless_provider(free_env, monkeypatch, capsys):
    from voice_agent import cli

    monkeypatch.setattr(cli, "load_config", lambda: load_config(free_env))
    monkeypatch.setattr(cli, "ping_provider", lambda cfg, provider: (True, "key hợp lệ"))
    assert cli.main(["check", "--online"]) == 0
    out = capsys.readouterr().out
    assert "piper: chạy offline" in out and "groq: key hợp lệ" in out


STT_PROMPT = "Hỏi đáp về lab Day 26: deadline nộp bài, repo GitHub, LMS, video demo."


@pytest.mark.parametrize("provider", ["groq", "openai"])
def test_stt_prompt_reaches_whisper_service(base_env, free_env, provider):
    from voice_agent.services import build_stt

    env = free_env if provider == "groq" else {**base_env, "STT_MODEL": ""}
    cfg = load_config({**env, "STT_PROMPT": STT_PROMPT})
    cfg.validate()
    assert build_stt(cfg)._settings.prompt == STT_PROMPT


def test_stt_prompt_is_optional(free_env):
    from voice_agent.services import build_stt

    cfg = load_config(free_env)
    assert cfg.stt_prompt == ""
    assert not build_stt(cfg)._settings.prompt


def test_stt_prompt_rejected_for_deepgram(base_env):
    env = {**base_env, "STT_PROVIDER": "deepgram", "DEEPGRAM_API_KEY": "dg-test"}
    with pytest.raises(ConfigError, match="STT_PROMPT chỉ dùng được"):
        load_config({**env, "STT_PROMPT": STT_PROMPT}).validate()


def test_stt_prompt_too_long_is_rejected(free_env):
    with pytest.raises(ConfigError, match="tối đa"):
        load_config({**free_env, "STT_PROMPT": "từ " * 300}).validate()
