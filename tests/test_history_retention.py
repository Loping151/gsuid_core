"""消息历史保留时长：启用 AI 留 12 小时，未启用留 1 小时且清掉静默会话。"""

import time

import pytest

from gsuid_core.models import Event
from gsuid_core.message_history.manager import HistoryManager, ai_config

HOUR = 3600.0


def _event(group: str) -> Event:
    return Event(bot_id="b", bot_self_id="s", user_id="u", group_id=group, user_type="group")


def _add(hm: HistoryManager, group: str, hours_ago: float = 0) -> None:
    hm.add_message(event=_event(group), role="user", content="x").timestamp = time.time() - hours_ago * HOUR


@pytest.mark.parametrize("ai_on, kept", [(True, 3), (False, 1)])
def test_retention_follows_ai_switch(monkeypatch, ai_on, kept):
    monkeypatch.setattr(ai_config.get_config("enable"), "data", ai_on)
    hm = HistoryManager()
    for hours_ago in (13, 4, 2, 0):
        _add(hm, "g1", hours_ago)
    assert hm.get_history_count(_event("g1")) == kept


@pytest.mark.parametrize("ai_on, kept", [(True, 1), (False, 0)])
def test_idle_session_is_swept_only_without_ai(monkeypatch, ai_on, kept):
    monkeypatch.setattr(ai_config.get_config("enable"), "data", ai_on)
    hm = HistoryManager()
    _add(hm, "idle", 2)
    hm._last_sweep = 0
    _add(hm, "busy")
    assert hm.get_history_count(_event("idle")) == kept
    assert hm.get_history_count(_event("busy")) == 1
    info = {v["group_id"]: v["history_length"] for v in hm.get_all_sessions_info().values()}
    assert info == {"idle": kept, "busy": 1}
