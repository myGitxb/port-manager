# Windows端口管理器

一个轻量级、开源的Windows桌面应用程序，用于管理系统端口和进程。支持端口查询、进程终止、智能搜索等功能。

![端口管理器](https://img.shields.io/badge/Python-3.6%2B-blue)
![PyQt5](https://img.shields.io/badge/PyQt5-5.15.9-green)
![License](https://img.shields.io/badge/License-MIT-yellow)
![Version](https://img.shields.io/badge/Version-1.0.0-lightgrey)

## 🚀 项目简介

本项目是一个基于Python + PyQt5开发的Windows端口管理工具，旨在帮助用户快速查看、搜索和管理系统端口及对应的进程。程序通过调用Windows系统命令实现功能，无需额外依赖，可直接运行或编译成独立的EXE文件。

### ✨ 核心功能

- 🔍 **端口查询** - 模拟 `netstat -ano | findstr :端口`，快速定位特定端口
- 📊 **端口扫描** - 模拟 `netstat -ano`，查看所有网络连接
- 🗑️ **进程终止** - 模拟 `taskkill /F /PID 进程ID`，强制结束进程
- 🔎 **智能搜索** - 实时过滤端口、进程名、PID、协议等信息
- 🎨 **状态标记** - 不同状态使用不同颜色高亮显示
- ⚡ **双击操作** - 双击表格行快速终止进程

## 🎯 适用场景

- 开发调试：查找占用特定端口的进程
- 系统维护：清理无用的网络连接
- 安全分析：监控异常端口连接
- 学习研究：了解Windows网络管理

## 📦 安装部署

### 环境要求

- Windows 7/8/10/11
- Python 3.6+
- 无需额外系统依赖

### 快速开始

```bash
# 1. 克隆或下载项目
cd 获取当前端口查杀

# 2. 安装依赖
pip install -r requirements.txt

# 3. 运行程序
python main.py
```

### 编译成EXE（可选）

```bash
# 使用PyInstaller编译
build.bat

# 生成文件: dist\端口管理器.exe
```

## 🎨 界面预览

```
┌─────────────────────────────────────────────────────────┐
│                    端口管理器                           │
├─────────────────────────────────────────────────────────┤
│ 控制面板                                                │
│ [端口号: 8080] [查询端口] [搜索: 进程名/PID] [刷新端口] [终止选中] │
├─────────────────────────────────────────────────────────┤
│ 状态: 扫描完成，找到 45 个端口                          │
├─────────────────────────────────────────────────────────┤
│ 协议  本地地址        端口   状态      PID   进程名      远程地址  │
│ TCP   0.0.0.0:80      80   LISTENING  4     System      0.0.0.0:0 │
│ TCP   127.0.0.1:3306  3306 ESTABLISHED 1234  mysqld.exe  127.0.0.1:54321 │
│ TCP   0.0.0.0:8080    8080 LISTENING  5678  python.exe  0.0.0.0:0 │
│ ...                                                     │
├─────────────────────────────────────────────────────────┤
│ 提示: 双击行可快速终止进程      记录数: 45              │
└─────────────────────────────────────────────────────────┘
```

## 📖 使用指南

### 基本操作

1. **查询特定端口**
   - 在"端口查询"输入框输入端口号（如8080）
   - 按回车或点击"查询端口"按钮
   - 结果将显示该端口的所有连接

2. **扫描所有端口**
   - 点击"刷新端口"按钮
   - 等待扫描完成（通常1-2秒）
   - 表格显示所有TCP/UDP连接

3. **搜索过滤**
   - 在"搜索"输入框输入关键词
   - 支持实时过滤（端口、进程名、PID、协议等）
   - 例如：输入"chrome"查看所有Chrome相关连接

4. **终止进程**
   - **方式一**：单击选择行 → 点击"终止选中进程" → 确认
   - **方式二**：双击某行 → 确认 → 快速终止

### 状态颜色说明

| 颜色 | 状态 | 说明 |
|------|------|------|
| 🟢 绿色 | LISTENING / ESTABLISHED | 活跃连接 |
| 🟠 橙色 | TIME_WAIT / CLOSE_WAIT | 等待状态 |
| 🔵 蓝色 | 进程名已识别 | 正常进程 |

## 🔧 技术实现

### 系统命令

```python
# 端口扫描
netstat -ano

# 端口查询
netstat -ano | findstr :端口号

# 进程名获取
tasklist /FO CSV /FI "PID eq 进程ID"

# 进程终止
taskkill /F /PID 进程ID
```

### 架构设计

```
┌─────────────────────────────────────────┐
│         GUI界面 (PyQt5)                 │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐ │
│  │ 查询框  │  │ 搜索框  │  │ 按钮组  │ │
│  └─────────┘  └─────────┘  └─────────┘ │
└─────────────────────────────────────────┘
           ↓ 异步调用
┌─────────────────────────────────────────┐
│      线程管理 (QThread)                 │
│  ┌─────────┐  ┌─────────┐             │
│  │ 扫描线程 │  │ 终止线程 │             │
│  └─────────┘  └─────────┘             │
└─────────────────────────────────────────┘
           ↓ 系统命令
┌─────────────────────────────────────────┐
│      Windows系统命令                    │
│  netstat, tasklist, taskkill           │
└─────────────────────────────────────────┘
```

### 核心代码示例

```python
class PortScannerThread(QThread):
    """端口扫描线程"""
    finished_signal = pyqtSignal(list)
    
    def run(self):
        # 调用系统命令
        cmd = "netstat -ano"
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding='gbk')
        
        # 解析结果
        ports = self.parse_netstat(result.stdout)
        self.finished_signal.emit(ports)
```

## 🛠️ 开发指南

### 项目结构

```
├── main.py              # 主程序入口
├── requirements.txt     # Python依赖
├── build.bat           # 编译脚本
└── README.md           # 项目文档
```

### 依赖说明

```txt
PyQt5==5.15.9          # GUI框架
pyinstaller==6.8.0     # 打包工具（可选）
```

### 二次开发

1. **添加新功能**：在 `PortManagerApp` 类中添加方法
2. **修改UI**：在 `init_ui()` 方法中调整界面
3. **优化性能**：修改 `PortScannerThread` 类

## 🤝 贡献指南

欢迎提交Issue和Pull Request！

### 贡献步骤

1. Fork 本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开 Pull Request

## 📄 开源协议

本项目采用 [MIT License](https://opensource.org/licenses/MIT) 开源。

```
MIT License

Copyright (c) 2026 你的名字

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

## 🐛 已知问题

1. **权限限制**：部分系统进程需要管理员权限才能终止
2. **中文编码**：在某些系统上可能需要调整编码为GBK
3. **性能**：端口较多时扫描可能需要1-2秒

## 📝 更新日志

### v1.0.0 (2026-01-07)
- ✅ 初始版本发布
- ✅ 端口查询功能
- ✅ 端口扫描功能
- ✅ 进程终止功能
- ✅ 智能搜索过滤
- ✅ 双击快速操作

## 📞 联系方式

如有问题或建议，欢迎通过以下方式联系：
- 提交Issue
- 发送邮件
- 创建Pull Request

## 🙏 致谢

- Python社区
- PyQt5开发团队
- Windows系统命令工具

---

**如果这个项目对你有帮助，请给个⭐ Star支持一下！**
