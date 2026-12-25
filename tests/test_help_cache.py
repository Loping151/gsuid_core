"""插件帮助图缓存：标记按权限分开，不把升级前留在磁盘上的旧图当成新图。"""

from __future__ import annotations

from pathlib import Path

import pytest
from PIL import Image

from gsuid_core.help import draw_new_plugin_help as d


def _draw(pm: int, desc: str, enable_cache: bool = True) -> None:
    d._get_new_help.__wrapped__(
        plugin_name="Demo",
        plugin_info={"v1": ""},
        plugin_icon=Image.new("RGBA", (64, 64)),
        plugin_help={"A": {"desc": "", "data": [{"name": desc, "desc": "", "eg": "x"}]}},
        pm=pm,
        enable_cache=enable_cache,
    )


def test_marker_is_per_pm(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(d, "get_res_path", lambda _name: tmp_path)
    monkeypatch.setattr(d, "cache", {})
    monkeypatch.setattr(d, "convert_img_sync", lambda img: img)
    stale = tmp_path / "Demo_3.jpg"
    stale.write_bytes(b"stale")

    _draw(6, "a")
    _draw(3, "a")
    assert stale.read_bytes() != b"stale"

    drawn = stale.stat().st_mtime_ns
    _draw(3, "a")
    assert stale.stat().st_mtime_ns == drawn


def test_disabled_cache_writes_nothing(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(d, "get_res_path", lambda _name: tmp_path)
    monkeypatch.setattr(d, "cache", {})
    monkeypatch.setattr(d, "convert_img_sync", lambda img: img)
    _draw(6, "a", enable_cache=False)
    assert not list(tmp_path.iterdir()) and not d.cache
