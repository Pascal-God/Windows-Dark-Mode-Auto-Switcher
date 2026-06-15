"""Windows Terminal color scheme switching via settings.json."""

import json
import logging
import os
from pathlib import Path

logger = logging.getLogger(__name__)

# Windows Terminal settings.json 可能位于以下两个路径之一
_LOCALAPPDATA = os.environ.get("LOCALAPPDATA", "")
_TERMINAL_PATHS = [
    # Microsoft Store 版本
    Path(_LOCALAPPDATA) / "Packages" / "Microsoft.WindowsTerminal_8wekyb3d8bbwe" / "LocalState" / "settings.json",
    # 非 Store 版本（scoop / winget / GitHub 发布版）
    Path(_LOCALAPPDATA) / "Microsoft" / "Windows Terminal" / "settings.json",
]


def _get_settings_path() -> Path | None:
    """返回第一个存在的 settings.json 路径，均不存在返回 None。"""
    for p in _TERMINAL_PATHS:
        if p.exists():
            return p
    return None


def is_installed() -> bool:
    """检查 Windows Terminal 是否已安装。"""
    return _get_settings_path() is not None


def get_current_theme() -> str | None:
    """读取当前 Windows Terminal 默认配色方案名称。"""
    path = _get_settings_path()
    if not path:
        return None

    try:
        with open(path, "r", encoding="utf-8") as f:
            settings = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError, PermissionError) as e:
        logger.debug("Cannot read Windows Terminal settings: %s", e)
        return None

    try:
        return settings["profiles"]["defaults"]["colorScheme"]
    except (KeyError, TypeError):
        return None


def set_theme(dark: bool, dark_theme: str = "One Half Dark",
              light_theme: str = "One Half Light") -> bool:
    """切换 Windows Terminal 默认配色方案。返回 True 表示成功。

    Args:
        dark: True 表示切换到深色方案，False 表示浅色。
        dark_theme: 深色模式使用的配色方案名称。
        light_theme: 浅色模式使用的配色方案名称。
    """
    path = _get_settings_path()
    if not path:
        logger.debug("Windows Terminal not installed, skipping")
        return False

    target_theme = dark_theme if dark else light_theme

    try:
        with open(path, "r", encoding="utf-8") as f:
            settings = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError, PermissionError) as e:
        logger.warning("Cannot read Windows Terminal settings: %s", e)
        return False

    # 确保嵌套结构存在
    if "profiles" not in settings:
        settings["profiles"] = {}
    if "defaults" not in settings["profiles"]:
        settings["profiles"]["defaults"] = {}

    current = settings["profiles"]["defaults"].get("colorScheme")
    if current == target_theme:
        logger.debug("Windows Terminal color scheme already set to %s", target_theme)
        return True

    settings["profiles"]["defaults"]["colorScheme"] = target_theme

    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(settings, f, indent=4, ensure_ascii=False)
        logger.info("Windows Terminal color scheme set to %s", target_theme)
        return True
    except PermissionError as e:
        logger.warning("Cannot write Windows Terminal settings: %s", e)
        return False
