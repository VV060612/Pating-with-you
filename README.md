# 🎨 Painting with You | 随心而绘

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![MediaPipe](https://img.shields.io/badge/MediaPipe-最新版-green?logo=google&logoColor=white)](https://mediapipe.dev/)
[![OpenCV](https://img.shields.io/badge/OpenCV-最新版-red?logo=opencv&logoColor=white)](https://opencv.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**Painting with You** 是一款基于增强现实 (AR) 技术的高性能隔空绘画应用。借助先进的手势识别技术，它能让你摆脱物理画笔的束缚，仅凭指尖即可在空气中创作炫酷的霓虹艺术。

---

## ✨ 核心特性

- **🖐️ 精准手势追踪：** 基于 MediaPipe Hand Landmarker，实现超低延迟、丝滑稳定的双向手部捕捉。
- **🖌️ 交互式 UI 引擎：** 采用层级树状结构的互动菜单，支持平滑滚动与动态反馈。
- **🌈 艺术家工具箱：**
  - **霓虹与纯色：** 提供发光玫瑰红、青色、金黄色等多种艺术色调。
  - **动态笔触：** 支持从极细 (Thin) 到特粗 (Ultra) 的多种笔刷规格。
  - **智能橡皮擦：** 提供不同尺寸的擦除工具，支持局部精准修改。
- **🎯 鹰眼准星：** 专为 AR 设计的交互准星，随手势状态实时变换，提供极致的视觉反馈。
- **🚀 快捷指令：** 支持一键清空画布、快速切换画笔模式等高效操作。

---

## 🕹️ 交互指南

### 1. 核心手势：捏合 (Pinch)
无论是绘图还是操作菜单，只需将 **大拇指与食指指尖捏合**：
- **捏合后移动：** 在画布上绘制线条。
- **在按钮上捏合：** 点击菜单选项或切换右下角的“开始/停止”按钮。

### 2. 菜单导航
- **展开菜单：** 点击左上角的 “MENU” 按钮查看详细设置。
- **滚动浏览：** 若菜单项较多，可点击并拖动菜单右侧的滚动条。
- **绘图开关：** 点击右下角的 “START/STOP” 按钮可随时开启或禁用绘图功能。

---

## 🛠️ 安装与运行

### 环境要求
- Python 3.10 或更高版本
- 电脑自带摄像头或外接摄像头

### 快速开始
1. **克隆仓库：**
   ```bash
   git clone https://github.com/your-username/painting-with-you.git
   cd painting-with-you
   ```

2. **安装依赖：**
   ```bash
   pip install -r requirements.txt
   ```

3. **启动程序：**
   ```bash
   python main.py
   ```

---

## 🏗️ 技术架构

- **核心逻辑：** Python
- **视觉引擎：** [MediaPipe Vision Tasks](https://developers.google.com/mediapipe/solutions/vision/hand_landmarker)
- **图形处理：** OpenCV (cv2)
- **数学运算：** NumPy

---

## 📜 开源协议

本项目基于 MIT 协议开源。详情请参阅 `LICENSE` 文件。

---

<p align="center">
  用 ❤️ 打造，致敬每一位数字艺术家。
</p>
