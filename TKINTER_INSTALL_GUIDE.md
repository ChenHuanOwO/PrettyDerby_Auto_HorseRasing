# tkinter模块安装指南

## 问题分析

您在运行GUI程序时遇到了以下错误：

```
ModuleNotFoundError: No module named 'tkinter'
```

这表明您的Python环境中缺少tkinter模块。tkinter是Python的标准GUI库，用于创建图形界面，但在某些Python安装中可能没有默认安装。

## 解决方案

### 在Windows系统上安装tkinter

#### 方法1：修复Python安装

1. 打开控制面板
2. 点击 "程序和功能"
3. 找到您的Python安装（例如：Python 3.13.0）
4. 右键点击并选择 "更改"
5. 在弹出的安装程序中，选择 "修改"
6. 确保选中了 "tcl/tk and IDLE" 选项
7. 点击 "下一步" 完成安装

#### 方法2：重新安装Python

如果修复安装不起作用，您可以尝试重新安装Python：

1. 从 [Python官网](https://www.python.org/downloads/windows/) 下载最新版本的Python安装程序
2. 运行安装程序
3. **务必勾选 "Add Python to PATH" 选项**
4. 点击 "Customize installation" 自定义安装
5. 确保 "tcl/tk and IDLE" 选项已被选中
6. 完成安装

### 验证tkinter是否安装成功

安装完成后，您可以通过以下方式验证tkinter是否已成功安装：

1. 打开命令提示符
2. 输入 `python` 并按回车键
3. 在Python交互式环境中，输入 `import tkinter` 并按回车键
4. 如果没有报错，则表示tkinter已成功安装
5. 输入 `exit()` 退出Python交互式环境

## 无GUI替代方案

如果您暂时无法安装tkinter，或者只需要使用核心功能，您可以使用无GUI版本的程序。我们已经为您创建了一个 `start_without_gui.bat` 文件，您可以直接双击运行它。

## 常见问题

### Q: 为什么我需要tkinter？
A: tkinter是Python的标准GUI库，赛马娘自动养马系统的GUI界面（advanced_gui.py和gui.py）依赖它来显示图形界面。

### Q: 安装tkinter需要额外的费用吗？
A: 不需要，tkinter是Python的标准库，是免费的。

### Q: 我可以只使用命令行版本吗？
A: 是的，您可以直接运行 `python umamusume_auto.py` 来使用命令行版本。