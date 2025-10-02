# 赛马娘自动养马系统 - 安装指南

## 快速安装方法

我们提供了多种安装方式，请尝试以下方法，从第一个开始，按顺序尝试：

### 方法1：使用修复版批处理文件

1. 找到并双击运行 `install_fixed.bat`
2. 等待安装过程完成
3. 如果安装成功，可以直接运行 `run.bat` (GUI版本) 或 `start_without_gui.bat` (无GUI版本)

### 方法2：使用PowerShell脚本

1. 右键点击 `install_with_powershell.ps1`
2. 选择 "使用PowerShell运行"
3. 如果出现安全提示，按 "R" 键允许运行
4. 等待安装过程完成

### 方法3：手动安装依赖

如果上述方法都失败，可以尝试手动安装依赖：

1. 按下 `Win + R` 键打开运行窗口
2. 输入 `cmd` 并按回车键打开命令提示符
3. 在命令提示符中依次运行以下命令：

```cmd
pip install pyautogui==0.9.53 -i https://pypi.tuna.tsinghua.edu.cn/simple --timeout 120
pip install opencv-python==4.7.0.72 -i https://pypi.tuna.tsinghua.edu.cn/simple --timeout 120
pip install numpy==1.24.2 Pillow==9.5.0 -i https://pypi.tuna.tsinghua.edu.cn/simple --timeout 120
```

## 常见问题解决方案

### 问题1：找不到Python或pip

- 确保已安装Python。可以从 [Python官网](https://www.python.org/downloads/) 下载最新版本
- 安装Python时，请勾选 "Add Python to PATH" 选项
- 如果已经安装Python但仍出现此问题，可能需要手动将Python添加到系统PATH

### 问题2：安装过程中出现网络错误

- 确保您的网络连接正常
- 尝试使用管理员权限运行安装脚本
- 检查防火墙设置，确保Python可以访问网络
- 尝试使用手机热点（如果在家中网络受限）

### 问题3：安装tkinter模块失败

- tkinter是Python的图形界面库，用于运行GUI版本
- 如果只需要核心功能，可以直接运行 `start_without_gui.bat` 来使用无GUI版本
- 或者，尝试使用系统的包管理器安装tkinter

### 问题4：命令提示符中的中文显示乱码

- 这是Windows命令提示符的编码问题
- 尝试使用PowerShell来运行脚本，它对Unicode支持更好
- 右键点击命令提示符窗口标题栏，选择 "属性" → "选项" → 勾选 "使用旧版控制台"

## 运行系统

依赖安装成功后，您可以：

- 运行GUI版本：双击 `run.bat`
- 运行无GUI版本：双击 `start_without_gui.bat`

如果在运行过程中遇到任何问题，请检查相关配置文件是否正确设置。