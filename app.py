#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Agent Next Pro 启动器

Qt Widgets + SQLite + 多标签
和 Flash 的 Tkinter/JSON 架构独立，数据也独立
"""

from __future__ import annotations

import argparse
import sys
import threading
import traceback
from pathlib import Path

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from pro.db import Database
from pro.single_instance import acquire
from pro.ui.main_window import MainWindow

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"


def _install_crash_log() -> None:
    log_dir = DATA_DIR / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    crash = log_dir / "crash.log"

    def hook(exc_type, exc, tb):
        try:
            with crash.open("a", encoding="utf-8") as handle:
                handle.write("".join(traceback.format_exception(exc_type, exc, tb)))
                handle.write("\n---\n")
        except Exception:
            pass
        sys.__excepthook__(exc_type, exc, tb)

    sys.excepthook = hook
    threading.excepthook = lambda args: hook(
        args.exc_type, args.exc_value, args.exc_traceback
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Agent Next Pro")
    parser.add_argument("--db", default=str(DATA_DIR / "agent_next_pro.db"))
    parser.add_argument("--reset-window", action="store_true", help="忽略保存的窗口状态")
    parser.add_argument("--console", action="store_true", help="启动时打开 Pro 控制台")
    args = parser.parse_args()

    if not acquire("AgentNextPro"):
        return 1
    _install_crash_log()

    db_path = Path(args.db)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    db = Database(db_path)
    app = QApplication(sys.argv)
    app.setApplicationName("Agent Next Pro")
    app.setOrganizationName("Agent Next")

    from pro.i18n import set_language

    set_language(str(db.get_setting("language", "zh")))
    window = MainWindow(db, db_path.parent, console=args.console)
    icon_path = ROOT / "icon.png"
    if icon_path.exists():
        app.setWindowIcon(QIcon(str(icon_path)))
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
