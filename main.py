#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
内网端口扫描器

一个用于扫描内网IP和端口的工具，支持IP范围和端口范围的扫描，
使用多线程提高扫描速度，并提供直观的GUI界面。
"""

import tkinter as tk
from gui import PortScannerGUI

if __name__ == "__main__":
    root = tk.Tk()
    app = PortScannerGUI(root)
    root.mainloop()