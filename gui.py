import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog
import threading
import logging
import os
import sys
import json
import time

# 导入主脚本模块
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from umamusume_auto import UmaMusumeAuto

# 创建日志处理器，将日志输出到UI
class TextHandler(logging.Handler):
    def __init__(self, text_widget):
        logging.Handler.__init__(self)
        self.text_widget = text_widget
        self.text_widget.config(state=tk.DISABLED)
    
    def emit(self, record):
        msg = self.format(record)
        def append():
            self.text_widget.config(state=tk.NORMAL)
            self.text_widget.insert(tk.END, msg + '\n')
            self.text_widget.see(tk.END)
            self.text_widget.config(state=tk.DISABLED)
        # 在UI线程中执行
        self.text_widget.after(0, append)

class UmaMusumeGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("赛马娘自动养马脚本")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
        
        # 设置中文显示
        self.style = ttk.Style()
        self.style.configure(
            "TLabel", 
            font=("SimHei", 10)
        )
        self.style.configure(
            "TButton", 
            font=("SimHei", 10)
        )
        self.style.configure(
            "Header.TLabel", 
            font=("SimHei", 12, "bold")
        )
        
        # 初始化主脚本实例
        self.uma_auto = None
        # 脚本运行线程
        self.script_thread = None
        # 当前选中的数据文件
        self.current_data_file = "data/training_plan.json"
        
        # 创建UI组件
        self.create_widgets()
        # 配置日志
        self.configure_logging()
        # 加载数据文件
        self.load_data_file()
    
    def create_widgets(self):
        """创建UI组件"""
        # 创建主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建顶部控制区
        control_frame = ttk.LabelFrame(main_frame, text="控制中心", padding="10")
        control_frame.pack(fill=tk.X, pady=5)
        
        # 启动按钮
        self.start_button = ttk.Button(control_frame, text="启动脚本", command=self.start_script)
        self.start_button.pack(side=tk.LEFT, padx=5)
        
        # 暂停按钮
        self.pause_button = ttk.Button(control_frame, text="暂停脚本", command=self.pause_script, state=tk.DISABLED)
        self.pause_button.pack(side=tk.LEFT, padx=5)
        
        # 恢复按钮
        self.resume_button = ttk.Button(control_frame, text="恢复脚本", command=self.resume_script, state=tk.DISABLED)
        self.resume_button.pack(side=tk.LEFT, padx=5)
        
        # 停止按钮
        self.stop_button = ttk.Button(control_frame, text="停止脚本", command=self.stop_script, state=tk.DISABLED)
        self.stop_button.pack(side=tk.LEFT, padx=5)
        
        # 数据文件选择器
        data_file_frame = ttk.Frame(control_frame)
        data_file_frame.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        
        self.data_file_label = ttk.Label(data_file_frame, text="数据文件:")
        self.data_file_label.pack(side=tk.LEFT, padx=5)
        
        self.data_file_path = tk.StringVar(value=self.current_data_file)
        self.data_file_entry = ttk.Entry(data_file_frame, textvariable=self.data_file_path, state=tk.DISABLED, width=40)
        self.data_file_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        
        self.browse_button = ttk.Button(data_file_frame, text="浏览", command=self.browse_data_file)
        self.browse_button.pack(side=tk.LEFT, padx=5)
        
        # 创建数据编辑区
        data_frame = ttk.LabelFrame(main_frame, text="养马数据", padding="10")
        data_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # 创建数据编辑文本框
        self.data_text = scrolledtext.ScrolledText(data_frame, wrap=tk.WORD, width=80, height=15, font=("SimHei", 10))
        self.data_text.pack(fill=tk.BOTH, expand=True)
        
        # 数据文件操作按钮
        data_actions_frame = ttk.Frame(data_frame)
        data_actions_frame.pack(fill=tk.X, pady=5)
        
        self.save_button = ttk.Button(data_actions_frame, text="保存数据", command=self.save_data_file)
        self.save_button.pack(side=tk.LEFT, padx=5)
        
        self.new_button = ttk.Button(data_actions_frame, text="新建数据", command=self.new_data_file)
        self.new_button.pack(side=tk.LEFT, padx=5)
        
        # 创建日志显示区
        log_frame = ttk.LabelFrame(main_frame, text="运行日志", padding="10")
        log_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # 创建日志文本框
        self.log_text = scrolledtext.ScrolledText(log_frame, wrap=tk.WORD, width=80, height=15, font=("SimHei", 10))
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # 创建底部状态栏
        self.status_var = tk.StringVar(value="就绪")
        self.status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def configure_logging(self):
        """配置日志系统"""
        # 获取根日志器
        root_logger = logging.getLogger()
        root_logger.setLevel(logging.INFO)
        
        # 清除已有的处理器
        for handler in root_logger.handlers[:]:
            root_logger.removeHandler(handler)
        
        # 创建文本处理器，将日志输出到UI
        text_handler = TextHandler(self.log_text)
        text_handler.setLevel(logging.INFO)
        text_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        text_handler.setFormatter(text_formatter)
        root_logger.addHandler(text_handler)
        
        # 创建文件处理器，将日志保存到文件
        file_handler = logging.FileHandler("umamusume_auto.log")
        file_handler.setLevel(logging.INFO)
        file_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        file_handler.setFormatter(file_formatter)
        root_logger.addHandler(file_handler)
    
    def browse_data_file(self):
        """浏览并选择数据文件"""
        file_path = filedialog.askopenfilename(
            title="选择养马数据文件",
            filetypes=[("JSON文件", "*.json"), ("所有文件", "*.*")],
            initialdir="data"
        )
        
        if file_path:
            self.current_data_file = file_path
            self.data_file_path.set(file_path)
            self.load_data_file()
    
    def load_data_file(self):
        """加载数据文件"""
        try:
            with open(self.current_data_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # 格式化JSON数据以便显示
                formatted_data = json.dumps(data, ensure_ascii=False, indent=4)
                self.data_text.delete(1.0, tk.END)
                self.data_text.insert(tk.END, formatted_data)
                self.status_var.set(f"已加载数据文件: {self.current_data_file}")
        except Exception as e:
            logging.error(f"加载数据文件失败: {e}")
            self.status_var.set(f"加载数据文件失败: {e}")
    
    def save_data_file(self):
        """保存数据文件"""
        try:
            # 尝试解析JSON数据
            data = json.loads(self.data_text.get(1.0, tk.END))
            # 保存到文件
            with open(self.current_data_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
            self.status_var.set(f"数据已保存到: {self.current_data_file}")
        except Exception as e:
            logging.error(f"保存数据文件失败: {e}")
            self.status_var.set(f"保存数据文件失败: {e}")
    
    def new_data_file(self):
        """创建新的数据文件"""
        # 创建示例数据
        example_data = {
            "training_plan": [
                {"day": 1, "activity": "训练", "type": "速度", "intensity": "高"},
                {"day": 2, "activity": "训练", "type": "体力", "intensity": "中"},
                {"day": 3, "activity": "比赛", "type": "初级", "target": "胜利"},
                {"day": 4, "activity": "休息", "type": "普通", "intensity": "低"}
            ],
            "attributes": {
                "speed": 50,
                "stamina": 40,
                "power": 30,
                "guts": 35,
                "intelligence": 45
            },
            "skills": ["起跑技巧", "弯道技巧", "直线加速"]
        }
        
        # 格式化JSON数据以便显示
        formatted_data = json.dumps(example_data, ensure_ascii=False, indent=4)
        self.data_text.delete(1.0, tk.END)
        self.data_text.insert(tk.END, formatted_data)
        
        # 提示用户保存
        self.status_var.set("已创建新数据，请保存")
    
    def start_script(self):
        """启动脚本"""
        # 首先保存数据
        self.save_data_file()
        
        # 创建主脚本实例
        self.uma_auto = UmaMusumeAuto()
        
        # 更新按钮状态
        self.start_button.config(state=tk.DISABLED)
        self.pause_button.config(state=tk.NORMAL)
        self.resume_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        self.browse_button.config(state=tk.DISABLED)
        self.save_button.config(state=tk.DISABLED)
        self.new_button.config(state=tk.DISABLED)
        
        # 创建并启动脚本线程
        self.script_thread = threading.Thread(target=self.uma_auto.start)
        self.script_thread.daemon = True
        self.script_thread.start()
        
        self.status_var.set("脚本已启动")
    
    def pause_script(self):
        """暂停脚本"""
        if self.uma_auto:
            self.uma_auto.pause()
            # 更新按钮状态
            self.pause_button.config(state=tk.DISABLED)
            self.resume_button.config(state=tk.NORMAL)
            self.status_var.set("脚本已暂停")
    
    def resume_script(self):
        """恢复脚本"""
        if self.uma_auto:
            self.uma_auto.resume()
            # 更新按钮状态
            self.pause_button.config(state=tk.NORMAL)
            self.resume_button.config(state=tk.DISABLED)
            self.status_var.set("脚本已恢复")
    
    def stop_script(self):
        """停止脚本"""
        if self.uma_auto:
            self.uma_auto.stop()
            # 等待脚本线程结束
            if self.script_thread and self.script_thread.is_alive():
                self.script_thread.join(timeout=5.0)
            
        # 更新按钮状态
        self.start_button.config(state=tk.NORMAL)
        self.pause_button.config(state=tk.DISABLED)
        self.resume_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.DISABLED)
        self.browse_button.config(state=tk.NORMAL)
        self.save_button.config(state=tk.NORMAL)
        self.new_button.config(state=tk.NORMAL)
        
        self.status_var.set("脚本已停止")

if __name__ == "__main__":
    # 创建主窗口
    root = tk.Tk()
    # 创建并运行GUI应用
    app = UmaMusumeGUI(root)
    # 启动主循环
    root.mainloop()