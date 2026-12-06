#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
《点燃我，温暖你》李峋同款跳动爱心
数学心形公式: (x^2 + y^2 - 1)^3 - x^2 * y^3 = 0
仅使用标准库，通过 ANSI 转义序列在终端渲染红色跳动爱心。
"""

import math
import sys
import time

COLS = 60
ROWS = 30
X_SPAN = 2.6
Y_SPAN = 2.7
FILL = "o"

RED = "\033[91m"
RESET = "\033[0m"
HIDE_CURSOR = "\033[?25l"
SHOW_CURSOR = "\033[?25h"
CLEAR = "\033[2J\033[H"


def heart_value(x, y):
    return (x * x + y * y - 1) ** 3 - x * x * y ** 3


def build_frame(scale):
    lines = []
    for r in range(ROWS):
        y = Y_SPAN / 2 - Y_SPAN * r / (ROWS - 1)
        row = []
        for c in range(COLS):
            x = -X_SPAN / 2 + X_SPAN * c / (COLS - 1)
            xs = x / scale
            ys = y / scale
            if heart_value(xs, ys) <= 0.02:
                row.append(FILL)
            else:
                row.append(" ")
        lines.append("".join(row).rstrip())
    return lines


def main():
    sys.stdout.write(HIDE_CURSOR)
    try:
        start = time.time()
        while True:
            t = time.time() - start
            # 心跳：用正弦做平滑缩放，模拟“咚—咚”的节奏
            scale = 1.0 + 0.12 * math.sin(t * 4.0)
            frame = build_frame(scale)
            sys.stdout.write(CLEAR)
            sys.stdout.write(RED)
            sys.stdout.write("\n".join(frame))
            sys.stdout.write(RESET)
            sys.stdout.flush()
            time.sleep(0.05)
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write(SHOW_CURSOR)
        sys.stdout.write(RESET + "\n")


if __name__ == "__main__":
    main()
