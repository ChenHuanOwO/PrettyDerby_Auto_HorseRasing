import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, simpledialog, filedialog
import threading
import logging
import os
import sys
import json
import time
import math
from datetime import datetime
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
import numpy as np

# 导入主脚本模块（尝试导入，如果失败也不影响GUI功能）
try:
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    from umamusume_auto import UmaMusumeAuto
    UMA_MODULE_AVAILABLE = True
except ImportError:
    UMA_MODULE_AVAILABLE = False
    print("警告: 未能导入umamusume_auto模块，自动养马功能将不可用")

# 确保中文显示正常
plt.rcParams["font.family"] = ["SimHei", "WenQuanYi Micro Hei", "Heiti TC"]

class DataManager:
    """数据管理类，负责加载、保存和验证数据"""
    def __init__(self):
        self.data = {
            "character": {
                "name": "",
                "type": "",
                "attributes": {
                    "speed": 0,
                    "stamina": 0,
                    "power": 0,
                    "guts": 0,
                    "intelligence": 0
                },
                "skills": [],
                "career": {
                    "wins": 0,
                    "races": 0,
                    "achievements": []
                }
            },
            "training_plan": [],
            "race_schedule": [],
            "card_deck": {
                "main_trainer": {
                    "name": "",
                    "skill": "",
                    "level": 1
                },
                "supporters": [
                    {"name": "", "skill": "", "level": 1},
                    {"name": "", "skill": "", "level": 1},
                    {"name": "", "skill": "", "level": 1},
                    {"name": "", "skill": "", "level": 1},
                    {"name": "", "skill": "", "level": 1}
                ],
                "strategy": ""
            },
            "strategy": {
                "training": {
                    "stamina_threshold": 20,
                    "max_consecutive_training": 3,
                    "rest_when_injured": True,
                    "attribute_balance": False
                },
                "race": {
                    "skip_race": True,
                    "race_selection": "highest_reward",
                    "min_energy_for_race": 50
                },
                "skill_learning": {
                    "priority_based": True,
                    "max_skills": 10,
                    "auto_upgrade": True
                }
            }
        }
        
        # 默认的马娘数据
        self.default_characters = [
            {"name": "特别周", "type": "英里", "speed": 70, "stamina": 60, "power": 50, "guts": 65, "intelligence": 55},
            {"name": "无声铃鹿", "type": "英里", "speed": 80, "stamina": 50, "power": 40, "guts": 55, "intelligence": 60},
            {"name": "东海帝王", "type": "中距离", "speed": 65, "stamina": 70, "power": 55, "guts": 70, "intelligence": 60},
            {"name": "伏特加", "type": "中距离", "speed": 65, "stamina": 65, "power": 70, "guts": 60, "intelligence": 50},
            {"name": "大和赤骥", "type": "长距离", "speed": 55, "stamina": 80, "power": 75, "guts": 65, "intelligence": 50},
            {"name": "黄金船", "type": "长距离", "speed": 60, "stamina": 75, "power": 70, "guts": 75, "intelligence": 45}
        ]
        
        # 默认的比赛数据
        self.default_races = [
            {"name": "东京杯", "type": "英里", "level": "初级", "reward": 10000, "experience": 500},
            {"name": "京都杯", "type": "英里", "level": "中级", "reward": 30000, "experience": 1000},
            {"name": "阪神杯", "type": "中距离", "level": "初级", "reward": 15000, "experience": 600},
            {"name": "中山杯", "type": "中距离", "level": "中级", "reward": 40000, "experience": 1200},
            {"name": "菊花赏", "type": "长距离", "level": "高级", "reward": 100000, "experience": 2000},
            {"name": "有马纪念", "type": "中距离", "level": "高级", "reward": 150000, "experience": 2500}
        ]
        
        # 默认的卡片数据
        self.default_trainers = [
            {"name": "无声铃鹿", "skill": "速度加成", "level": 5},
            {"name": "东海帝王", "skill": "体力回复", "level": 5},
            {"name": "伏特加", "skill": "力量提升", "level": 5},
            {"name": "大和赤骥", "skill": "耐力增强", "level": 5},
            {"name": "黄金船", "skill": "意志力提升", "level": 5}
        ]
        
        self.default_supporters = [
            {"name": "特别周", "skill": "团队协作", "level": 4},
            {"name": "目白麦昆", "skill": "战术指导", "level": 4},
            {"name": "菱亚马逊", "skill": "起跑辅助", "level": 3},
            {"name": "曼城茶座", "skill": "训练效率提升", "level": 3},
            {"name": "优秀素质", "skill": "技能学习加速", "level": 3},
            {"name": "成田白仁", "skill": "弯道技巧提升", "level": 3}
        ]
    
    def load_data(self, file_path):
        """从文件加载数据"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                self.data = json.load(f)
            return True
        except Exception as e:
            logging.error(f"加载数据失败: {e}")
            return False
    
    def save_data(self, file_path):
        """保存数据到文件"""
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, ensure_ascii=False, indent=4)
            return True
        except Exception as e:
            logging.error(f"保存数据失败: {e}")
            return False
    
    def get_character_data(self):
        """获取马娘数据"""
        return self.data["character"]
    
    def set_character_data(self, character_data):
        """设置马娘数据"""
        self.data["character"] = character_data
    
    def get_training_plan(self):
        """获取训练计划"""
        return self.data["training_plan"]
    
    def set_training_plan(self, training_plan):
        """设置训练计划"""
        self.data["training_plan"] = training_plan
    
    def get_race_schedule(self):
        """获取比赛日程"""
        return self.data["race_schedule"]
    
    def set_race_schedule(self, race_schedule):
        """设置比赛日程"""
        self.data["race_schedule"] = race_schedule
    
    def get_card_deck(self):
        """获取卡组配置"""
        return self.data["card_deck"]
    
    def set_card_deck(self, card_deck):
        """设置卡组配置"""
        self.data["card_deck"] = card_deck
    
    def get_strategy(self):
        """获取策略配置"""
        return self.data["strategy"]
    
    def set_strategy(self, strategy):
        """设置策略配置"""
        self.data["strategy"] = strategy
    
    def get_default_characters(self):
        """获取默认马娘列表"""
        return self.default_characters
    
    def get_default_races(self):
        """获取默认比赛列表"""
        return self.default_races
    
    def get_default_trainers(self):
        """获取默认训练师列表"""
        return self.default_trainers
    
    def get_default_supporters(self):
        """获取默认支援卡列表"""
        return self.default_supporters
    
    def export_to_training_plan(self):
        """将数据导出为训练计划格式"""
        training_plan = []
        
        # 合并训练计划和比赛日程
        all_activities = []
        
        # 添加训练计划
        for item in self.data["training_plan"]:
            all_activities.append({
                "day": item["day"],
                "activity": "训练",
                "type": item["type"],
                "intensity": item["intensity"],
                "target_attribute": item.get("target_attribute", ""),
                "priority": item.get("priority", 0)
            })
        
        # 添加比赛日程
        for item in self.data["race_schedule"]:
            all_activities.append({
                "day": item["day"],
                "activity": "比赛",
                "type": item["level"],
                "target": item.get("target", "胜利"),
                "race_name": item["name"],
                "priority": item.get("priority", 0)
            })
        
        # 添加休息日（每7天）
        max_day = max([item["day"] for item in all_activities]) if all_activities else 0
        for day in range(7, max_day + 1, 7):
            # 检查该天是否已有活动
            if not any(item["day"] == day for item in all_activities):
                all_activities.append({
                    "day": day,
                    "activity": "休息",
                    "type": "普通",
                    "intensity": "低",
                    "recovery": 20,
                    "priority": 0
                })
        
        # 按天数排序
        all_activities.sort(key=lambda x: x["day"])
        
        return {
            "training_plan": all_activities,
            "attributes": self.data["character"]["attributes"],
            "skills": self.data["character"]["skills"],
            "strategy": self.data["strategy"]
        }

class CharacterFrame(ttk.LabelFrame):
    """马娘选择和配置界面"""
    def __init__(self, parent, data_manager, on_data_changed):
        super().__init__(parent, text="马娘配置")
        self.data_manager = data_manager
        self.on_data_changed = on_data_changed
        
        # 创建UI组件
        self.create_widgets()
        # 加载数据
        self.load_character_data()
    
    def create_widgets(self):
        """创建界面组件"""
        # 马娘选择区域
        select_frame = ttk.Frame(self)
        select_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(select_frame, text="选择马娘:").pack(side=tk.LEFT, padx=5)
        
        self.character_combobox = ttk.Combobox(select_frame, width=20)
        self.character_combobox.pack(side=tk.LEFT, padx=5)
        self.character_combobox.bind("<<ComboboxSelected>>", self.on_character_selected)
        
        ttk.Button(select_frame, text="自定义", command=self.custom_character).pack(side=tk.LEFT, padx=5)
        
        # 属性显示区域
        attributes_frame = ttk.Frame(self)
        attributes_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # 创建属性标签和滑块
        self.attribute_vars = {}
        self.attribute_sliders = {}
        
        attributes = ["speed", "stamina", "power", "guts", "intelligence"]
        attribute_names = {"speed": "速度", "stamina": "体力", "power": "力量", "guts": "意志力", "intelligence": "智力"}
        
        # 创建图表
        self.fig, self.ax = plt.subplots(figsize=(4, 3), subplot_kw=dict(polar=True))
        self.canvas = FigureCanvasTkAgg(self.fig, master=attributes_frame)
        self.canvas.get_tk_widget().pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # 创建属性控制区域
        controls_frame = ttk.Frame(attributes_frame)
        controls_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        for attr in attributes:
            attr_frame = ttk.Frame(controls_frame)
            attr_frame.pack(fill=tk.X, padx=5, pady=2)
            
            self.attribute_vars[attr] = tk.IntVar(value=0)
            
            ttk.Label(attr_frame, text=attribute_names[attr], width=10).pack(side=tk.LEFT, padx=5)
            ttk.Label(attr_frame, textvariable=self.attribute_vars[attr], width=5).pack(side=tk.RIGHT, padx=5)
            
            slider = ttk.Scale(attr_frame, from_=0, to=100, orient=tk.HORIZONTAL, 
                              command=lambda value, a=attr: self.on_attribute_changed(a, value))
            slider.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
            self.attribute_sliders[attr] = slider
        
        # 技能管理区域
        skills_frame = ttk.LabelFrame(self, text="技能管理")
        skills_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # 技能列表
        self.skills_listbox = tk.Listbox(skills_frame, width=40, height=6)
        self.skills_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 技能操作按钮
        skills_buttons_frame = ttk.Frame(skills_frame)
        skills_buttons_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=5, pady=5)
        
        ttk.Button(skills_buttons_frame, text="添加技能", command=self.add_skill).pack(fill=tk.X, pady=2)
        ttk.Button(skills_buttons_frame, text="删除技能", command=self.remove_skill).pack(fill=tk.X, pady=2)
        ttk.Button(skills_buttons_frame, text="编辑技能", command=self.edit_skill).pack(fill=tk.X, pady=2)
        
        # 初始化默认马娘列表
        self.populate_character_combobox()
    
    def populate_character_combobox(self):
        """填充马娘下拉列表"""
        characters = self.data_manager.get_default_characters()
        names = [char["name"] for char in characters]
        names.insert(0, "自定义")
        self.character_combobox['values'] = names
        self.character_combobox.current(0)
    
    def load_character_data(self):
        """加载马娘数据"""
        character_data = self.data_manager.get_character_data()
        
        # 设置属性值
        attributes = character_data["attributes"]
        for attr, value in attributes.items():
            if attr in self.attribute_vars:
                self.attribute_vars[attr].set(value)
                self.attribute_sliders[attr].set(value)
        
        # 更新雷达图
        self.update_radar_chart()
        
        # 加载技能列表
        self.skills_listbox.delete(0, tk.END)
        for skill in character_data["skills"]:
            self.skills_listbox.insert(tk.END, f"{skill['name']} (Lv.{skill['level']})")
    
    def on_character_selected(self, event):
        """当选择马娘时触发"""
        selected = self.character_combobox.get()
        
        if selected == "自定义":
            # 保留当前自定义数据
            return
        
        # 查找对应的马娘数据
        characters = self.data_manager.get_default_characters()
        for char in characters:
            if char["name"] == selected:
                # 更新属性值
                self.attribute_vars["speed"].set(char["speed"])
                self.attribute_vars["stamina"].set(char["stamina"])
                self.attribute_vars["power"].set(char["power"])
                self.attribute_vars["guts"].set(char["guts"])
                self.attribute_vars["intelligence"].set(char["intelligence"])
                
                # 更新滑块
                for attr in ["speed", "stamina", "power", "guts", "intelligence"]:
                    self.attribute_sliders[attr].set(char[attr])
                
                # 更新雷达图
                self.update_radar_chart()
                
                # 更新数据管理器
                character_data = self.data_manager.get_character_data()
                character_data["name"] = char["name"]
                character_data["type"] = char["type"]
                character_data["attributes"] = {
                    "speed": char["speed"],
                    "stamina": char["stamina"],
                    "power": char["power"],
                    "guts": char["guts"],
                    "intelligence": char["intelligence"]
                }
                self.data_manager.set_character_data(character_data)
                self.on_data_changed()
                
                break
    
    def custom_character(self):
        """自定义马娘"""
        name = simpledialog.askstring("自定义马娘", "请输入马娘名称:")
        if not name:
            return
        
        # 弹出类型选择对话框
        type_window = tk.Toplevel(self)
        type_window.title("选择马娘类型")
        type_window.geometry("300x200")
        type_window.resizable(False, False)
        
        ttk.Label(type_window, text="请选择马娘类型:", font=("SimHei", 10)).pack(pady=20)
        
        type_var = tk.StringVar(value="英里")
        types_frame = ttk.Frame(type_window)
        types_frame.pack(pady=10)
        
        for race_type in ["英里", "中距离", "长距离"]:
            ttk.Radiobutton(types_frame, text=race_type, variable=type_var, value=race_type).pack(side=tk.LEFT, padx=10)
        
        def on_ok():
            # 更新数据
            character_data = self.data_manager.get_character_data()
            character_data["name"] = name
            character_data["type"] = type_var.get()
            self.data_manager.set_character_data(character_data)
            
            # 更新下拉列表
            self.character_combobox.current(0)  # 选择自定义
            
            # 通知数据已更改
            self.on_data_changed()
            
            type_window.destroy()
        
        ttk.Button(type_window, text="确定", command=on_ok).pack(pady=10)
    
    def on_attribute_changed(self, attribute, value):
        """当属性值改变时触发"""
        int_value = int(float(value))
        self.attribute_vars[attribute].set(int_value)
        
        # 更新数据
        character_data = self.data_manager.get_character_data()
        character_data["attributes"][attribute] = int_value
        self.data_manager.set_character_data(character_data)
        
        # 更新雷达图
        self.update_radar_chart()
        
        # 通知数据已更改
        self.on_data_changed()
    
    def update_radar_chart(self):
        """更新雷达图"""
        # 清除现有图表
        self.ax.clear()
        
        # 获取属性值
        attributes = [
            self.attribute_vars["speed"].get(),
            self.attribute_vars["stamina"].get(),
            self.attribute_vars["power"].get(),
            self.attribute_vars["guts"].get(),
            self.attribute_vars["intelligence"].get()
        ]
        
        # 属性名称
        labels = ["速度", "体力", "力量", "意志力", "智力"]
        
        # 计算角度
        angles = np.linspace(0, 2*np.pi, len(labels), endpoint=False).tolist()
        
        # 闭合雷达图
        attributes = np.concatenate((attributes, [attributes[0]]))
        angles = angles + [angles[0]]
        labels = labels + [labels[0]]
        
        # 绘制雷达图
        self.ax.plot(angles, attributes, 'o-', linewidth=2)
        self.ax.fill(angles, attributes, alpha=0.25)
        
        # 设置标签
        self.ax.set_thetagrids(np.degrees(angles[:-1]), labels[:-1])
        
        # 设置范围
        self.ax.set_ylim(0, 100)
        
        # 设置标题
        character_data = self.data_manager.get_character_data()
        if character_data["name"]:
            self.ax.set_title(f"{character_data['name']} 的属性")
        else:
            self.ax.set_title("马娘属性雷达图")
        
        # 刷新图表
        self.canvas.draw()
    
    def add_skill(self):
        """添加技能"""
        # 弹出添加技能对话框
        skill_window = tk.Toplevel(self)
        skill_window.title("添加技能")
        skill_window.geometry("300x200")
        skill_window.resizable(False, False)
        
        ttk.Label(skill_window, text="技能名称:", font=("SimHei", 10)).pack(pady=10)
        skill_name_entry = ttk.Entry(skill_window, width=25)
        skill_name_entry.pack(pady=5)
        
        ttk.Label(skill_window, text="技能等级:", font=("SimHei", 10)).pack(pady=5)
        level_var = tk.IntVar(value=1)
        level_spinbox = ttk.Spinbox(skill_window, from_=1, to=10, textvariable=level_var, width=5)
        level_spinbox.pack(pady=5)
        
        def on_add():
            skill_name = skill_name_entry.get().strip()
            if not skill_name:
                messagebox.showerror("错误", "技能名称不能为空")
                return
            
            # 添加技能到数据
            character_data = self.data_manager.get_character_data()
            character_data["skills"].append({
                "name": skill_name,
                "level": level_var.get(),
                "priority": len(character_data["skills"]) + 1
            })
            self.data_manager.set_character_data(character_data)
            
            # 更新技能列表
            self.skills_listbox.insert(tk.END, f"{skill_name} (Lv.{level_var.get()})")
            
            # 通知数据已更改
            self.on_data_changed()
            
            skill_window.destroy()
        
        button_frame = ttk.Frame(skill_window)
        button_frame.pack(pady=10)
        
        ttk.Button(button_frame, text="添加", command=on_add).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="取消", command=skill_window.destroy).pack(side=tk.LEFT, padx=10)
    
    def remove_skill(self):
        """删除技能"""
        selection = self.skills_listbox.curselection()
        if not selection:
            messagebox.showinfo("提示", "请先选择要删除的技能")
            return
        
        index = selection[0]
        
        # 从数据中删除技能
        character_data = self.data_manager.get_character_data()
        character_data["skills"].pop(index)
        
        # 重新计算优先级
        for i, skill in enumerate(character_data["skills"]):
            skill["priority"] = i + 1
        
        self.data_manager.set_character_data(character_data)
        
        # 从列表中删除
        self.skills_listbox.delete(index)
        
        # 通知数据已更改
        self.on_data_changed()
    
    def edit_skill(self):
        """编辑技能"""
        selection = self.skills_listbox.curselection()
        if not selection:
            messagebox.showinfo("提示", "请先选择要编辑的技能")
            return
        
        index = selection[0]
        
        # 获取当前技能数据
        character_data = self.data_manager.get_character_data()
        skill = character_data["skills"][index]
        
        # 弹出编辑技能对话框
        skill_window = tk.Toplevel(self)
        skill_window.title("编辑技能")
        skill_window.geometry("300x200")
        skill_window.resizable(False, False)
        
        ttk.Label(skill_window, text="技能名称:", font=("SimHei", 10)).pack(pady=10)
        skill_name_entry = ttk.Entry(skill_window, width=25)
        skill_name_entry.insert(0, skill["name"])
        skill_name_entry.pack(pady=5)
        
        ttk.Label(skill_window, text="技能等级:", font=("SimHei", 10)).pack(pady=5)
        level_var = tk.IntVar(value=skill["level"])
        level_spinbox = ttk.Spinbox(skill_window, from_=1, to=10, textvariable=level_var, width=5)
        level_spinbox.pack(pady=5)
        
        def on_update():
            skill_name = skill_name_entry.get().strip()
            if not skill_name:
                messagebox.showerror("错误", "技能名称不能为空")
                return
            
            # 更新技能数据
            character_data["skills"][index]["name"] = skill_name
            character_data["skills"][index]["level"] = level_var.get()
            self.data_manager.set_character_data(character_data)
            
            # 更新技能列表
            self.skills_listbox.delete(index)
            self.skills_listbox.insert(index, f"{skill_name} (Lv.{level_var.get()})")
            self.skills_listbox.selection_set(index)
            
            # 通知数据已更改
            self.on_data_changed()
            
            skill_window.destroy()
        
        button_frame = ttk.Frame(skill_window)
        button_frame.pack(pady=10)
        
        ttk.Button(button_frame, text="更新", command=on_update).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="取消", command=skill_window.destroy).pack(side=tk.LEFT, padx=10)

class RaceScheduleFrame(ttk.LabelFrame):
    """比赛日程管理界面"""
    def __init__(self, parent, data_manager, on_data_changed):
        super().__init__(parent, text="比赛日程")
        self.data_manager = data_manager
        self.on_data_changed = on_data_changed
        
        # 创建UI组件
        self.create_widgets()
        # 加载数据
        self.load_race_schedule()
    
    def create_widgets(self):
        """创建界面组件"""
        # 顶部按钮区域
        buttons_frame = ttk.Frame(self)
        buttons_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Button(buttons_frame, text="添加比赛", command=self.add_race).pack(side=tk.LEFT, padx=5)
        ttk.Button(buttons_frame, text="编辑比赛", command=self.edit_race).pack(side=tk.LEFT, padx=5)
        ttk.Button(buttons_frame, text="删除比赛", command=self.delete_race).pack(side=tk.LEFT, padx=5)
        ttk.Button(buttons_frame, text="清空日程", command=self.clear_schedule).pack(side=tk.LEFT, padx=5)
        
        # 比赛表格
        columns = ("day", "name", "type", "level", "target", "priority")
        
        self.races_tree = ttk.Treeview(self, columns=columns, show="headings", height=10)
        
        # 设置列标题
        self.races_tree.heading("day", text="天数")
        self.races_tree.heading("name", text="比赛名称")
        self.races_tree.heading("type", text="比赛类型")
        self.races_tree.heading("level", text="等级")
        self.races_tree.heading("target", text="目标")
        self.races_tree.heading("priority", text="优先级")
        
        # 设置列宽
        self.races_tree.column("day", width=60, anchor=tk.CENTER)
        self.races_tree.column("name", width=150, anchor=tk.W)
        self.races_tree.column("type", width=80, anchor=tk.CENTER)
        self.races_tree.column("level", width=80, anchor=tk.CENTER)
        self.races_tree.column("target", width=80, anchor=tk.CENTER)
        self.races_tree.column("priority", width=60, anchor=tk.CENTER)
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.races_tree.yview)
        self.races_tree.configure(yscroll=scrollbar.set)
        
        # 布局表格和滚动条
        self.races_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=5)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, pady=5)
    
    def load_race_schedule(self):
        """加载比赛日程数据"""
        # 清空表格
        for item in self.races_tree.get_children():
            self.races_tree.delete(item)
        
        # 加载数据
        race_schedule = self.data_manager.get_race_schedule()
        
        # 按天数排序
        race_schedule.sort(key=lambda x: x["day"])
        
        # 填充表格
        for race in race_schedule:
            self.races_tree.insert("", tk.END, values=(
                race["day"],
                race["name"],
                race["type"],
                race["level"],
                race.get("target", "胜利"),
                race.get("priority", 0)
            ))
    
    def add_race(self):
        """添加比赛"""
        # 弹出添加比赛对话框
        race_window = tk.Toplevel(self)
        race_window.title("添加比赛")
        race_window.geometry("400x300")
        race_window.resizable(False, False)
        
        # 比赛名称
        ttk.Label(race_window, text="比赛名称:", font=("SimHei", 10)).grid(row=0, column=0, sticky=tk.W, padx=10, pady=10)
        
        # 比赛名称下拉选择
        race_name_var = tk.StringVar()
        race_name_combobox = ttk.Combobox(race_window, textvariable=race_name_var, width=20)
        
        # 加载默认比赛
        default_races = self.data_manager.get_default_races()
        race_names = [race["name"] for race in default_races]
        race_names.insert(0, "自定义")
        race_name_combobox['values'] = race_names
        race_name_combobox.current(0)
        race_name_combobox.grid(row=0, column=1, sticky=tk.W, padx=10, pady=10)
        
        # 自定义比赛名称输入框
        custom_name_var = tk.StringVar()
        custom_name_entry = ttk.Entry(race_window, textvariable=custom_name_var, width=20)
        custom_name_entry.grid(row=1, column=1, sticky=tk.W, padx=10, pady=5)
        
        # 比赛天数
        ttk.Label(race_window, text="比赛天数:", font=("SimHei", 10)).grid(row=2, column=0, sticky=tk.W, padx=10, pady=10)
        day_var = tk.IntVar(value=1)
        day_spinbox = ttk.Spinbox(race_window, from_=1, to=365, textvariable=day_var, width=5)
        day_spinbox.grid(row=2, column=1, sticky=tk.W, padx=10, pady=10)
        
        # 比赛类型
        ttk.Label(race_window, text="比赛类型:", font=("SimHei", 10)).grid(row=3, column=0, sticky=tk.W, padx=10, pady=10)
        type_var = tk.StringVar(value="英里")
        type_frame = ttk.Frame(race_window)
        type_frame.grid(row=3, column=1, sticky=tk.W, padx=10, pady=10)
        
        for race_type in ["英里", "中距离", "长距离"]:
            ttk.Radiobutton(type_frame, text=race_type, variable=type_var, value=race_type).pack(side=tk.LEFT, padx=5)
        
        # 比赛等级
        ttk.Label(race_window, text="比赛等级:", font=("SimHei", 10)).grid(row=4, column=0, sticky=tk.W, padx=10, pady=10)
        level_var = tk.StringVar(value="初级")
        level_combobox = ttk.Combobox(race_window, textvariable=level_var, values=["初级", "中级", "高级"], width=10)
        level_combobox.grid(row=4, column=1, sticky=tk.W, padx=10, pady=10)
        
        # 比赛目标
        ttk.Label(race_window, text="比赛目标:", font=("SimHei", 10)).grid(row=5, column=0, sticky=tk.W, padx=10, pady=10)
        target_var = tk.StringVar(value="胜利")
        target_combobox = ttk.Combobox(race_window, textvariable=target_var, 
                                      values=["胜利", "前三名", "完成比赛"], width=10)
        target_combobox.grid(row=5, column=1, sticky=tk.W, padx=10, pady=10)
        
        # 优先级
        ttk.Label(race_window, text="优先级:", font=("SimHei", 10)).grid(row=6, column=0, sticky=tk.W, padx=10, pady=10)
        priority_var = tk.IntVar(value=0)
        priority_spinbox = ttk.Spinbox(race_window, from_=0, to=10, textvariable=priority_var, width=5)
        priority_spinbox.grid(row=6, column=1, sticky=tk.W, padx=10, pady=10)
        
        # 当选择默认比赛时自动填充相关信息
        def on_race_selected(event):
            selected = race_name_combobox.get()
            if selected == "自定义":
                custom_name_entry.config(state=tk.NORMAL)
                return
            
            custom_name_entry.config(state=tk.DISABLED)
            custom_name_var.set("")
            
            # 查找对应的比赛数据
            for race in default_races:
                if race["name"] == selected:
                    type_var.set(race["type"])
                    level_var.set(race["level"])
                    break
        
        race_name_combobox.bind("<<ComboboxSelected>>", on_race_selected)
        
        def on_add():
            selected = race_name_combobox.get()
            
            # 确定比赛名称
            if selected == "自定义":
                race_name = custom_name_var.get().strip()
                if not race_name:
                    messagebox.showerror("错误", "比赛名称不能为空")
                    return
            else:
                race_name = selected
            
            # 检查是否已存在同一天的比赛
            race_schedule = self.data_manager.get_race_schedule()
            for race in race_schedule:
                if race["day"] == day_var.get():
                    messagebox.showerror("错误", f"第{day_var.get()}天已经安排了比赛")
                    return
            
            # 添加比赛到数据
            new_race = {
                "day": day_var.get(),
                "name": race_name,
                "type": type_var.get(),
                "level": level_var.get(),
                "target": target_var.get(),
                "priority": priority_var.get()
            }
            
            race_schedule.append(new_race)
            self.data_manager.set_race_schedule(race_schedule)
            
            # 更新表格
            self.load_race_schedule()
            
            # 通知数据已更改
            self.on_data_changed()
            
            race_window.destroy()
        
        # 按钮区域
        button_frame = ttk.Frame(race_window)
        button_frame.grid(row=7, column=0, columnspan=2, pady=10)
        
        ttk.Button(button_frame, text="添加", command=on_add).pack(side=tk.LEFT, padx=20)
        ttk.Button(button_frame, text="取消", command=race_window.destroy).pack(side=tk.LEFT, padx=20)
    
    def edit_race(self):
        """编辑比赛"""
        selection = self.races_tree.selection()
        if not selection:
            messagebox.showinfo("提示", "请先选择要编辑的比赛")
            return
        
        item = selection[0]
        values = self.races_tree.item(item, "values")
        
        # 获取当前比赛数据
        race_schedule = self.data_manager.get_race_schedule()
        race_index = -1
        
        for i, race in enumerate(race_schedule):
            if race["day"] == int(values[0]) and race["name"] == values[1]:
                race_index = i
                current_race = race
                break
        
        if race_index == -1:
            messagebox.showerror("错误", "找不到对应的比赛数据")
            return
        
        # 弹出编辑比赛对话框
        race_window = tk.Toplevel(self)
        race_window.title("编辑比赛")
        race_window.geometry("400x300")
        race_window.resizable(False, False)
        
        # 比赛名称
        ttk.Label(race_window, text="比赛名称:", font=("SimHei", 10)).grid(row=0, column=0, sticky=tk.W, padx=10, pady=10)
        name_var = tk.StringVar(value=current_race["name"])
        name_entry = ttk.Entry(race_window, textvariable=name_var, width=20)
        name_entry.grid(row=0, column=1, sticky=tk.W, padx=10, pady=10)
        
        # 比赛天数
        ttk.Label(race_window, text="比赛天数:", font=("SimHei", 10)).grid(row=1, column=0, sticky=tk.W, padx=10, pady=10)
        day_var = tk.IntVar(value=current_race["day"])
        day_spinbox = ttk.Spinbox(race_window, from_=1, to=365, textvariable=day_var, width=5)
        day_spinbox.grid(row=1, column=1, sticky=tk.W, padx=10, pady=10)
        
        # 比赛类型
        ttk.Label(race_window, text="比赛类型:", font=("SimHei", 10)).grid(row=2, column=0, sticky=tk.W, padx=10, pady=10)
        type_var = tk.StringVar(value=current_race["type"])
        type_frame = ttk.Frame(race_window)
        type_frame.grid(row=2, column=1, sticky=tk.W, padx=10, pady=10)
        
        for race_type in ["英里", "中距离", "长距离"]:
            ttk.Radiobutton(type_frame, text=race_type, variable=type_var, value=race_type).pack(side=tk.LEFT, padx=5)
        
        # 比赛等级
        ttk.Label(race_window, text="比赛等级:", font=("SimHei", 10)).grid(row=3, column=0, sticky=tk.W, padx=10, pady=10)
        level_var = tk.StringVar(value=current_race["level"])
        level_combobox = ttk.Combobox(race_window, textvariable=level_var, values=["初级", "中级", "高级"], width=10)
        level_combobox.grid(row=3, column=1, sticky=tk.W, padx=10, pady=10)
        
        # 比赛目标
        ttk.Label(race_window, text="比赛目标:", font=("SimHei", 10)).grid(row=4, column=0, sticky=tk.W, padx=10, pady=10)
        target_var = tk.StringVar(value=current_race.get("target", "胜利"))
        target_combobox = ttk.Combobox(race_window, textvariable=target_var, 
                                      values=["胜利", "前三名", "完成比赛"], width=10)
        target_combobox.grid(row=4, column=1, sticky=tk.W, padx=10, pady=10)
        
        # 优先级
        ttk.Label(race_window, text="优先级:", font=("SimHei", 10)).grid(row=5, column=0, sticky=tk.W, padx=10, pady=10)
        priority_var = tk.IntVar(value=current_race.get("priority", 0))
        priority_spinbox = ttk.Spinbox(race_window, from_=0, to=10, textvariable=priority_var, width=5)
        priority_spinbox.grid(row=5, column=1, sticky=tk.W, padx=10, pady=10)
        
        def on_update():
            race_name = name_var.get().strip()
            if not race_name:
                messagebox.showerror("错误", "比赛名称不能为空")
                return
            
            # 检查是否已存在同一天的其他比赛
            for i, race in enumerate(race_schedule):
                if i != race_index and race["day"] == day_var.get():
                    messagebox.showerror("错误", f"第{day_var.get()}天已经安排了比赛")
                    return
            
            # 更新比赛数据
            race_schedule[race_index] = {
                "day": day_var.get(),
                "name": race_name,
                "type": type_var.get(),
                "level": level_var.get(),
                "target": target_var.get(),
                "priority": priority_var.get()
            }
            
            self.data_manager.set_race_schedule(race_schedule)
            
            # 更新表格
            self.load_race_schedule()
            
            # 通知数据已更改
            self.on_data_changed()
            
            race_window.destroy()
        
        # 按钮区域
        button_frame = ttk.Frame(race_window)
        button_frame.grid(row=6, column=0, columnspan=2, pady=10)
        
        ttk.Button(button_frame, text="更新", command=on_update).pack(side=tk.LEFT, padx=20)
        ttk.Button(button_frame, text="取消", command=race_window.destroy).pack(side=tk.LEFT, padx=20)
    
    def delete_race(self):
        """删除比赛"""
        selection = self.races_tree.selection()
        if not selection:
            messagebox.showinfo("提示", "请先选择要删除的比赛")
            return
        
        item = selection[0]
        values = self.races_tree.item(item, "values")
        
        # 确认删除
        if not messagebox.askyesno("确认删除", f"确定要删除第{values[0]}天的{values[1]}吗？"):
            return
        
        # 获取当前比赛数据
        race_schedule = self.data_manager.get_race_schedule()
        
        # 过滤掉要删除的比赛
        new_schedule = []
        for race in race_schedule:
            if not (race["day"] == int(values[0]) and race["name"] == values[1]):
                new_schedule.append(race)
        
        self.data_manager.set_race_schedule(new_schedule)
        
        # 更新表格
        self.load_race_schedule()
        
        # 通知数据已更改
        self.on_data_changed()
    
    def clear_schedule(self):
        """清空比赛日程"""
        # 确认清空
        if not messagebox.askyesno("确认清空", "确定要清空所有比赛日程吗？"):
            return
        
        # 清空数据
        self.data_manager.set_race_schedule([])
        
        # 更新表格
        self.load_race_schedule()
        
        # 通知数据已更改
        self.on_data_changed()

class TrainingPlanFrame(ttk.LabelFrame):
    """训练计划管理界面"""
    def __init__(self, parent, data_manager, on_data_changed):
        super().__init__(parent, text="训练计划")
        self.data_manager = data_manager
        self.on_data_changed = on_data_changed
        
        # 创建UI组件
        self.create_widgets()
        # 加载数据
        self.load_training_plan()
    
    def create_widgets(self):
        """创建界面组件"""
        # 顶部按钮区域
        buttons_frame = ttk.Frame(self)
        buttons_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Button(buttons_frame, text="添加训练", command=self.add_training).pack(side=tk.LEFT, padx=5)
        ttk.Button(buttons_frame, text="编辑训练", command=self.edit_training).pack(side=tk.LEFT, padx=5)
        ttk.Button(buttons_frame, text="删除训练", command=self.delete_training).pack(side=tk.LEFT, padx=5)
        ttk.Button(buttons_frame, text="清空计划", command=self.clear_plan).pack(side=tk.LEFT, padx=5)
        ttk.Button(buttons_frame, text="自动生成", command=self.auto_generate).pack(side=tk.LEFT, padx=5)
        
        # 训练表格
        columns = ("day", "type", "intensity", "target_attribute", "priority")
        
        self.trainings_tree = ttk.Treeview(self, columns=columns, show="headings", height=10)
        
        # 设置列标题
        self.trainings_tree.heading("day", text="天数")
        self.trainings_tree.heading("type", text="训练类型")
        self.trainings_tree.heading("intensity", text="强度")
        self.trainings_tree.heading("target_attribute", text="目标属性")
        self.trainings_tree.heading("priority", text="优先级")
        
        # 设置列宽
        self.trainings_tree.column("day", width=60, anchor=tk.CENTER)
        self.trainings_tree.column("type", width=100, anchor=tk.CENTER)
        self.trainings_tree.column("intensity", width=80, anchor=tk.CENTER)
        self.trainings_tree.column("target_attribute", width=100, anchor=tk.CENTER)
        self.trainings_tree.column("priority", width=60, anchor=tk.CENTER)
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.trainings_tree.yview)
        self.trainings_tree.configure(yscroll=scrollbar.set)
        
        # 布局表格和滚动条
        self.trainings_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=5)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, pady=5)
    
    def load_training_plan(self):
        """加载训练计划数据"""
        # 清空表格
        for item in self.trainings_tree.get_children():
            self.trainings_tree.delete(item)
        
        # 加载数据
        training_plan = self.data_manager.get_training_plan()
        
        # 按天数排序
        training_plan.sort(key=lambda x: x["day"])
        
        # 填充表格
        for training in training_plan:
            attribute_names = {
                "speed": "速度",
                "stamina": "体力",
                "power": "力量",
                "guts": "意志力",
                "intelligence": "智力"
            }
            
            target_attribute = training.get("target_attribute", "")
            display_attribute = attribute_names.get(target_attribute, "")
            
            self.trainings_tree.insert("", tk.END, values=(
                training["day"],
                training["type"],
                training["intensity"],
                display_attribute,
                training.get("priority", 0)
            ))
    
    def add_training(self):
        """添加训练"""
        # 弹出添加训练对话框
        training_window = tk.Toplevel(self)
        training_window.title("添加训练")
        training_window.geometry("400x250")
        training_window.resizable(False, False)
        
        # 训练天数
        ttk.Label(training_window, text="训练天数:", font=("SimHei", 10)).grid(row=0, column=0, sticky=tk.W, padx=10, pady=10)
        day_var = tk.IntVar(value=1)
        day_spinbox = ttk.Spinbox(training_window, from_=1, to=365, textvariable=day_var, width=5)
        day_spinbox.grid(row=0, column=1, sticky=tk.W, padx=10, pady=10)
        
        # 训练类型
        ttk.Label(training_window, text="训练类型:", font=("SimHei", 10)).grid(row=1, column=0, sticky=tk.W, padx=10, pady=10)
        type_var = tk.StringVar(value="速度")
        type_combobox = ttk.Combobox(training_window, textvariable=type_var, 
                                    values=["速度", "体力", "力量", "意志力", "智力"], width=10)
        type_combobox.grid(row=1, column=1, sticky=tk.W, padx=10, pady=10)
        
        # 训练强度
        ttk.Label(training_window, text="训练强度:", font=("SimHei", 10)).grid(row=2, column=0, sticky=tk.W, padx=10, pady=10)
        intensity_var = tk.StringVar(value="中")
        intensity_combobox = ttk.Combobox(training_window, textvariable=intensity_var, 
                                         values=["低", "中", "高"], width=10)
        intensity_combobox.grid(row=2, column=1, sticky=tk.W, padx=10, pady=10)
        
        # 优先级
        ttk.Label(training_window, text="优先级:", font=("SimHei", 10)).grid(row=3, column=0, sticky=tk.W, padx=10, pady=10)
        priority_var = tk.IntVar(value=0)
        priority_spinbox = ttk.Spinbox(training_window, from_=0, to=10, textvariable=priority_var, width=5)
        priority_spinbox.grid(row=3, column=1, sticky=tk.W, padx=10, pady=10)
        
        def on_add():
            # 检查是否已存在同一天的训练或比赛
            training_plan = self.data_manager.get_training_plan()
            race_schedule = self.data_manager.get_race_schedule()
            
            for training in training_plan:
                if training["day"] == day_var.get():
                    messagebox.showerror("错误", f"第{day_var.get()}天已经安排了训练")
                    return
            
            for race in race_schedule:
                if race["day"] == day_var.get():
                    messagebox.showerror("错误", f"第{day_var.get()}天已经安排了比赛")
                    return
            
            # 确定目标属性
            attribute_map = {
                "速度": "speed",
                "体力": "stamina",
                "力量": "power",
                "意志力": "guts",
                "智力": "intelligence"
            }
            
            # 添加训练到数据
            new_training = {
                "day": day_var.get(),
                "type": type_var.get(),
                "intensity": intensity_var.get(),
                "target_attribute": attribute_map[type_var.get()],
                "priority": priority_var.get()
            }
            
            training_plan.append(new_training)
            self.data_manager.set_training_plan(training_plan)
            
            # 更新表格
            self.load_training_plan()
            
            # 通知数据已更改
            self.on_data_changed()
            
            training_window.destroy()
        
        # 按钮区域
        button_frame = ttk.Frame(training_window)
        button_frame.grid(row=4, column=0, columnspan=2, pady=10)
        
        ttk.Button(button_frame, text="添加", command=on_add).pack(side=tk.LEFT, padx=20)
        ttk.Button(button_frame, text="取消", command=training_window.destroy).pack(side=tk.LEFT, padx=20)
    
    def edit_training(self):
        """编辑训练"""
        selection = self.trainings_tree.selection()
        if not selection:
            messagebox.showinfo("提示", "请先选择要编辑的训练")
            return
        
        item = selection[0]
        values = self.trainings_tree.item(item, "values")
        
        # 获取当前训练数据
        training_plan = self.data_manager.get_training_plan()
        training_index = -1
        
        for i, training in enumerate(training_plan):
            if training["day"] == int(values[0]) and training["type"] == values[1]:
                training_index = i
                current_training = training
                break
        
        if training_index == -1:
            messagebox.showerror("错误", "找不到对应的训练数据")
            return
        
        # 弹出编辑训练对话框
        training_window = tk.Toplevel(self)
        training_window.title("编辑训练")
        training_window.geometry("400x250")
        training_window.resizable(False, False)
        
        # 训练天数
        ttk.Label(training_window, text="训练天数:", font=("SimHei", 10)).grid(row=0, column=0, sticky=tk.W, padx=10, pady=10)
        day_var = tk.IntVar(value=current_training["day"])
        day_spinbox = ttk.Spinbox(training_window, from_=1, to=365, textvariable=day_var, width=5)
        day_spinbox.grid(row=0, column=1, sticky=tk.W, padx=10, pady=10)
        
        # 训练类型
        ttk.Label(training_window, text="训练类型:", font=("SimHei", 10)).grid(row=1, column=0, sticky=tk.W, padx=10, pady=10)
        type_var = tk.StringVar(value=current_training["type"])
        type_combobox = ttk.Combobox(training_window, textvariable=type_var, 
                                    values=["速度", "体力", "力量", "意志力", "智力"], width=10)
        type_combobox.grid(row=1, column=1, sticky=tk.W, padx=10, pady=10)
        
        # 训练强度
        ttk.Label(training_window, text="训练强度:", font=("SimHei", 10)).grid(row=2, column=0, sticky=tk.W, padx=10, pady=10)
        intensity_var = tk.StringVar(value=current_training["intensity"])
        intensity_combobox = ttk.Combobox(training_window, textvariable=intensity_var, 
                                         values=["低", "中", "高"], width=10)
        intensity_combobox.grid(row=2, column=1, sticky=tk.W, padx=10, pady=10)
        
        # 优先级
        ttk.Label(training_window, text="优先级:", font=("SimHei", 10)).grid(row=3, column=0, sticky=tk.W, padx=10, pady=10)
        priority_var = tk.IntVar(value=current_training.get("priority", 0))
        priority_spinbox = ttk.Spinbox(training_window, from_=0, to=10, textvariable=priority_var, width=5)
        priority_spinbox.grid(row=3, column=1, sticky=tk.W, padx=10, pady=10)
        
        def on_update():
            # 检查是否已存在同一天的其他训练或比赛
            race_schedule = self.data_manager.get_race_schedule()
            
            for i, training in enumerate(training_plan):
                if i != training_index and training["day"] == day_var.get():
                    messagebox.showerror("错误", f"第{day_var.get()}天已经安排了训练")
                    return
            
            for race in race_schedule:
                if race["day"] == day_var.get():
                    messagebox.showerror("错误", f"第{day_var.get()}天已经安排了比赛")
                    return
            
            # 确定目标属性
            attribute_map = {
                "速度": "speed",
                "体力": "stamina",
                "力量": "power",
                "意志力": "guts",
                "智力": "intelligence"
            }
            
            # 更新训练数据
            training_plan[training_index] = {
                "day": day_var.get(),
                "type": type_var.get(),
                "intensity": intensity_var.get(),
                "target_attribute": attribute_map[type_var.get()],
                "priority": priority_var.get()
            }
            
            self.data_manager.set_training_plan(training_plan)
            
            # 更新表格
            self.load_training_plan()
            
            # 通知数据已更改
            self.on_data_changed()
            
            training_window.destroy()
        
        # 按钮区域
        button_frame = ttk.Frame(training_window)
        button_frame.grid(row=4, column=0, columnspan=2, pady=10)
        
        ttk.Button(button_frame, text="更新", command=on_update).pack(side=tk.LEFT, padx=20)
        ttk.Button(button_frame, text="取消", command=training_window.destroy).pack(side=tk.LEFT, padx=20)
    
    def delete_training(self):
        """删除训练"""
        selection = self.trainings_tree.selection()
        if not selection:
            messagebox.showinfo("提示", "请先选择要删除的训练")
            return
        
        item = selection[0]
        values = self.trainings_tree.item(item, "values")
        
        # 确认删除
        if not messagebox.askyesno("确认删除", f"确定要删除第{values[0]}天的{values[1]}训练吗？"):
            return
        
        # 获取当前训练数据
        training_plan = self.data_manager.get_training_plan()
        
        # 过滤掉要删除的训练
        new_plan = []
        for training in training_plan:
            if not (training["day"] == int(values[0]) and training["type"] == values[1]):
                new_plan.append(training)
        
        self.data_manager.set_training_plan(new_plan)
        
        # 更新表格
        self.load_training_plan()
        
        # 通知数据已更改
        self.on_data_changed()
    
    def clear_plan(self):
        """清空训练计划"""
        # 确认清空
        if not messagebox.askyesno("确认清空", "确定要清空所有训练计划吗？"):
            return
        
        # 清空数据
        self.data_manager.set_training_plan([])
        
        # 更新表格
        self.load_training_plan()
        
        # 通知数据已更改
        self.on_data_changed()
    
    def auto_generate(self):
        """自动生成训练计划"""
        # 弹出自动生成对话框
        auto_gen_window = tk.Toplevel(self)
        auto_gen_window.title("自动生成训练计划")
        auto_gen_window.geometry("400x300")
        auto_gen_window.resizable(False, False)
        
        # 训练天数
        ttk.Label(auto_gen_window, text="训练总天数:", font=("SimHei", 10)).grid(row=0, column=0, sticky=tk.W, padx=10, pady=10)
        days_var = tk.IntVar(value=30)
        days_spinbox = ttk.Spinbox(auto_gen_window, from_=7, to=365, textvariable=days_var, width=5)
        days_spinbox.grid(row=0, column=1, sticky=tk.W, padx=10, pady=10)
        
        # 重点提升属性
        ttk.Label(auto_gen_window, text="重点提升属性:", font=("SimHei", 10)).grid(row=1, column=0, sticky=tk.W, padx=10, pady=10)
        
        # 创建复选框
        attributes_frame = ttk.Frame(auto_gen_window)
        attributes_frame.grid(row=1, column=1, sticky=tk.W, padx=10, pady=10)
        
        # 创建属性复选框变量
        attr_vars = {
            "speed": tk.BooleanVar(value=True),
            "stamina": tk.BooleanVar(value=True),
            "power": tk.BooleanVar(value=False),
            "guts": tk.BooleanVar(value=False),
            "intelligence": tk.BooleanVar(value=False)
        }
        
        # 创建复选框
        ttk.Checkbutton(attributes_frame, text="速度", variable=attr_vars["speed"]).pack(side=tk.TOP, anchor=tk.W, pady=2)
        ttk.Checkbutton(attributes_frame, text="体力", variable=attr_vars["stamina"]).pack(side=tk.TOP, anchor=tk.W, pady=2)
        ttk.Checkbutton(attributes_frame, text="力量", variable=attr_vars["power"]).pack(side=tk.TOP, anchor=tk.W, pady=2)
        ttk.Checkbutton(attributes_frame, text="意志力", variable=attr_vars["guts"]).pack(side=tk.TOP, anchor=tk.W, pady=2)
        ttk.Checkbutton(attributes_frame, text="智力", variable=attr_vars["intelligence"]).pack(side=tk.TOP, anchor=tk.W, pady=2)
        
        # 训练强度
        ttk.Label(auto_gen_window, text="训练强度:", font=("SimHei", 10)).grid(row=2, column=0, sticky=tk.W, padx=10, pady=10)
        intensity_var = tk.StringVar(value="中")
        intensity_frame = ttk.Frame(auto_gen_window)
        intensity_frame.grid(row=2, column=1, sticky=tk.W, padx=10, pady=10)
        
        for intensity in ["低", "中", "高"]:
            ttk.Radiobutton(intensity_frame, text=intensity, variable=intensity_var, value=intensity).pack(side=tk.LEFT, padx=5)
        
        # 是否包含休息日
        include_rest_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(auto_gen_window, text="每7天安排休息日", variable=include_rest_var).grid(row=3, column=0, columnspan=2, sticky=tk.W, padx=20, pady=10)
        
        def on_generate():
            # 获取选中的属性
            selected_attrs = []
            attribute_names = {
                "speed": "速度",
                "stamina": "体力",
                "power": "力量",
                "guts": "意志力",
                "intelligence": "智力"
            }
            
            for attr_key, var in attr_vars.items():
                if var.get():
                    selected_attrs.append(attr_key)
            
            if not selected_attrs:
                messagebox.showerror("错误", "请至少选择一个重点提升属性")
                return
            
            # 清空现有计划
            new_plan = []
            
            # 生成训练计划
            days = days_var.get()
            intensity = intensity_var.get()
            include_rest = include_rest_var.get()
            
            # 计算每个属性的训练天数
            total_selected = len(selected_attrs)
            days_per_attr = math.floor(days / total_selected)
            
            # 生成训练计划
            current_day = 1
            for attr_key in selected_attrs:
                for _ in range(days_per_attr):
                    # 检查是否是休息日
                    if include_rest and current_day % 7 == 0:
                        # 跳过休息日
                        current_day += 1
                        if current_day > days:
                            break
                    
                    # 添加训练项目
                    new_plan.append({
                        "day": current_day,
                        "type": attribute_names[attr_key],
                        "intensity": intensity,
                        "target_attribute": attr_key,
                        "priority": 0
                    })
                    
                    current_day += 1
                    if current_day > days:
                        break
                
                if current_day > days:
                    break
            
            # 如果还有剩余天数，继续分配
            while current_day <= days:
                # 检查是否是休息日
                if include_rest and current_day % 7 == 0:
                    current_day += 1
                    continue
                
                # 循环使用选中的属性
                attr_key = selected_attrs[(current_day - 1) % len(selected_attrs)]
                new_plan.append({
                    "day": current_day,
                    "type": attribute_names[attr_key],
                    "intensity": intensity,
                    "target_attribute": attr_key,
                    "priority": 0
                })
                
                current_day += 1
            
            # 保存新计划
            self.data_manager.set_training_plan(new_plan)
            
            # 更新表格
            self.load_training_plan()
            
            # 通知数据已更改
            self.on_data_changed()
            
            auto_gen_window.destroy()
            messagebox.showinfo("成功", f"已成功生成{len(new_plan)}天的训练计划")
        
        # 按钮区域
        button_frame = ttk.Frame(auto_gen_window)
        button_frame.grid(row=4, column=0, columnspan=2, pady=10)
        
        ttk.Button(button_frame, text="生成", command=on_generate).pack(side=tk.LEFT, padx=20)
        ttk.Button(button_frame, text="取消", command=auto_gen_window.destroy).pack(side=tk.LEFT, padx=20)

class CardDeckFrame(ttk.LabelFrame):
    """卡组配置界面"""
    def __init__(self, parent, data_manager, on_data_changed):
        super().__init__(parent, text="卡组配置")
        self.data_manager = data_manager
        self.on_data_changed = on_data_changed
        
        # 创建UI组件
        self.create_widgets()
        # 加载数据
        self.load_card_deck()
    
    def create_widgets(self):
        """创建界面组件"""
        # 主训练师配置
        main_trainer_frame = ttk.LabelFrame(self, text="主训练师")
        main_trainer_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # 主训练师选择
        ttk.Label(main_trainer_frame, text="选择训练师:", font=("SimHei", 10)).grid(row=0, column=0, sticky=tk.W, padx=10, pady=10)
        
        self.main_trainer_combobox = ttk.Combobox(main_trainer_frame, width=20)
        self.main_trainer_combobox.grid(row=0, column=1, sticky=tk.W, padx=10, pady=10)
        self.main_trainer_combobox.bind("<<ComboboxSelected>>", self.on_main_trainer_selected)
        
        # 主训练师等级
        ttk.Label(main_trainer_frame, text="等级:", font=("SimHei", 10)).grid(row=0, column=2, sticky=tk.W, padx=10, pady=10)
        self.main_trainer_level_var = tk.IntVar(value=1)
        self.main_trainer_level_spinbox = ttk.Spinbox(main_trainer_frame, from_=1, to=10, textvariable=self.main_trainer_level_var, width=5)
        self.main_trainer_level_spinbox.grid(row=0, column=3, sticky=tk.W, padx=10, pady=10)
        
        # 主训练师技能
        ttk.Label(main_trainer_frame, text="技能:", font=("SimHei", 10)).grid(row=1, column=0, sticky=tk.W, padx=10, pady=10)
        self.main_trainer_skill_var = tk.StringVar(value="")
        ttk.Label(main_trainer_frame, textvariable=self.main_trainer_skill_var, font=("SimHei", 10)).grid(row=1, column=1, sticky=tk.W, padx=10, pady=10)
        
        # 支援卡配置
        supporters_frame = ttk.LabelFrame(self, text="支援卡配置")
        supporters_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # 创建5个支援卡配置区域
        self.supporter_frames = []
        self.supporter_comboboxes = []
        self.supporter_skill_vars = []
        self.supporter_level_vars = []
        
        for i in range(5):
            frame = ttk.Frame(supporters_frame)
            frame.pack(fill=tk.X, padx=10, pady=5)
            
            ttk.Label(frame, text=f"支援卡 {i+1}:", font=("SimHei", 10)).pack(side=tk.LEFT, padx=5)
            
            combobox = ttk.Combobox(frame, width=20)
            combobox.pack(side=tk.LEFT, padx=5)
            combobox.bind("<<ComboboxSelected>>", lambda event, idx=i: self.on_supporter_selected(event, idx))
            
            skill_var = tk.StringVar(value="")
            ttk.Label(frame, textvariable=skill_var, font=("SimHei", 10), width=15).pack(side=tk.LEFT, padx=5)
            
            ttk.Label(frame, text="等级:", font=("SimHei", 10)).pack(side=tk.LEFT, padx=5)
            level_var = tk.IntVar(value=1)
            spinbox = ttk.Spinbox(frame, from_=1, to=10, textvariable=level_var, width=5)
            spinbox.pack(side=tk.LEFT, padx=5)
            
            self.supporter_frames.append(frame)
            self.supporter_comboboxes.append(combobox)
            self.supporter_skill_vars.append(skill_var)
            self.supporter_level_vars.append(level_var)
        
        # 战术选择
        strategy_frame = ttk.Frame(self)
        strategy_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(strategy_frame, text="选择战术:", font=("SimHei", 10)).pack(side=tk.LEFT, padx=10, pady=10)
        self.strategy_var = tk.StringVar(value="均衡发展")
        strategy_combobox = ttk.Combobox(strategy_frame, textvariable=self.strategy_var, 
                                        values=["均衡发展", "速度优先", "耐力优先", "力量优先", "意志力优先", "智力优先"], width=15)
        strategy_combobox.pack(side=tk.LEFT, padx=10, pady=10)
        strategy_combobox.bind("<<ComboboxSelected>>", self.on_strategy_changed)
        
        # 初始化下拉列表
        self.populate_trainers_list()
        self.populate_supporters_lists()
    
    def populate_trainers_list(self):
        """填充训练师列表"""
        trainers = self.data_manager.get_default_trainers()
        names = [trainer["name"] for trainer in trainers]
        names.insert(0, "自定义")
        self.main_trainer_combobox['values'] = names
        self.main_trainer_combobox.current(0)
    
    def populate_supporters_lists(self):
        """填充支援卡列表"""
        supporters = self.data_manager.get_default_supporters()
        names = [supporter["name"] for supporter in supporters]
        names.insert(0, "自定义")
        
        for combobox in self.supporter_comboboxes:
            combobox['values'] = names
            combobox.current(0)
    
    def load_card_deck(self):
        """加载卡组数据"""
        card_deck = self.data_manager.get_card_deck()
        
        # 加载主训练师数据
        main_trainer = card_deck["main_trainer"]
        if main_trainer["name"]:
            # 尝试在默认训练师中查找
            trainers = self.data_manager.get_default_trainers()
            found = False
            for i, trainer in enumerate(trainers):
                if trainer["name"] == main_trainer["name"]:
                    self.main_trainer_combobox.current(i + 1)  # +1 因为有"自定义"选项
                    self.main_trainer_skill_var.set(trainer["skill"])
                    found = True
                    break
            
            if not found:
                # 自定义训练师
                self.main_trainer_combobox.current(0)
                self.main_trainer_skill_var.set(main_trainer["skill"])
        
        self.main_trainer_level_var.set(main_trainer["level"])
        
        # 加载支援卡数据
        supporters = card_deck["supporters"]
        default_supporters = self.data_manager.get_default_supporters()
        
        for i, supporter in enumerate(supporters):
            if i < len(self.supporter_comboboxes):
                if supporter["name"]:
                    # 尝试在默认支援卡中查找
                    found = False
                    for j, default_sup in enumerate(default_supporters):
                        if default_sup["name"] == supporter["name"]:
                            self.supporter_comboboxes[i].current(j + 1)  # +1 因为有"自定义"选项
                            self.supporter_skill_vars[i].set(default_sup["skill"])
                            found = True
                            break
                    
                    if not found:
                        # 自定义支援卡
                        self.supporter_comboboxes[i].current(0)
                        self.supporter_skill_vars[i].set(supporter["skill"])
                
                self.supporter_level_vars[i].set(supporter["level"])
        
        # 加载战术
        if card_deck["strategy"]:
            self.strategy_var.set(card_deck["strategy"])
    
    def on_main_trainer_selected(self, event):
        """当选择主训练师时触发"""
        selected = self.main_trainer_combobox.get()
        
        if selected == "自定义":
            # 弹出自定义训练师对话框
            self.custom_main_trainer()
            return
        
        # 查找对应的训练师数据
        trainers = self.data_manager.get_default_trainers()
        for trainer in trainers:
            if trainer["name"] == selected:
                self.main_trainer_skill_var.set(trainer["skill"])
                self.main_trainer_level_var.set(trainer["level"])
                
                # 更新数据
                self.update_card_deck()
                break
    
    def on_supporter_selected(self, event, index):
        """当选择支援卡时触发"""
        selected = self.supporter_comboboxes[index].get()
        
        if selected == "自定义":
            # 弹出自定义支援卡对话框
            self.custom_supporter(index)
            return
        
        # 查找对应的支援卡数据
        supporters = self.data_manager.get_default_supporters()
        for supporter in supporters:
            if supporter["name"] == selected:
                self.supporter_skill_vars[index].set(supporter["skill"])
                self.supporter_level_vars[index].set(supporter["level"])
                
                # 更新数据
                self.update_card_deck()
                break
    
    def on_strategy_changed(self, event):
        """当战术改变时触发"""
        self.update_card_deck()
    
    def custom_main_trainer(self):
        """自定义主训练师"""
        # 弹出自定义训练师对话框
        trainer_window = tk.Toplevel(self)
        trainer_window.title("自定义主训练师")
        trainer_window.geometry("350x200")
        trainer_window.resizable(False, False)
        
        ttk.Label(trainer_window, text="训练师名称:", font=("SimHei", 10)).grid(row=0, column=0, sticky=tk.W, padx=10, pady=10)
        name_var = tk.StringVar()
        name_entry = ttk.Entry(trainer_window, textvariable=name_var, width=20)
        name_entry.grid(row=0, column=1, sticky=tk.W, padx=10, pady=10)
        
        ttk.Label(trainer_window, text="训练师技能:", font=("SimHei", 10)).grid(row=1, column=0, sticky=tk.W, padx=10, pady=10)
        skill_var = tk.StringVar()
        skill_entry = ttk.Entry(trainer_window, textvariable=skill_var, width=20)
        skill_entry.grid(row=1, column=1, sticky=tk.W, padx=10, pady=10)
        
        def on_ok():
            name = name_var.get().strip()
            skill = skill_var.get().strip()
            
            if not name:
                messagebox.showerror("错误", "训练师名称不能为空")
                return
            
            # 更新界面
            # 注意：这里不会修改下拉列表，仅更新技能显示
            self.main_trainer_skill_var.set(skill)
            
            # 更新数据
            self.update_card_deck()
            
            trainer_window.destroy()
        
        # 按钮区域
        button_frame = ttk.Frame(trainer_window)
        button_frame.grid(row=2, column=0, columnspan=2, pady=10)
        
        ttk.Button(button_frame, text="确定", command=on_ok).pack(side=tk.LEFT, padx=20)
        ttk.Button(button_frame, text="取消", command=trainer_window.destroy).pack(side=tk.LEFT, padx=20)
    
    def custom_supporter(self, index):
        """自定义支援卡"""
        # 弹出自定义支援卡对话框
        supporter_window = tk.Toplevel(self)
        supporter_window.title(f"自定义支援卡 {index+1}")
        supporter_window.geometry("350x200")
        supporter_window.resizable(False, False)
        
        ttk.Label(supporter_window, text="支援卡名称:", font=("SimHei", 10)).grid(row=0, column=0, sticky=tk.W, padx=10, pady=10)
        name_var = tk.StringVar()
        name_entry = ttk.Entry(supporter_window, textvariable=name_var, width=20)
        name_entry.grid(row=0, column=1, sticky=tk.W, padx=10, pady=10)
        
        ttk.Label(supporter_window, text="支援卡技能:", font=("SimHei", 10)).grid(row=1, column=0, sticky=tk.W, padx=10, pady=10)
        skill_var = tk.StringVar()
        skill_entry = ttk.Entry(supporter_window, textvariable=skill_var, width=20)
        skill_entry.grid(row=1, column=1, sticky=tk.W, padx=10, pady=10)
        
        def on_ok():
            name = name_var.get().strip()
            skill = skill_var.get().strip()
            
            if not name:
                messagebox.showerror("错误", "支援卡名称不能为空")
                return
            
            # 更新界面
            # 注意：这里不会修改下拉列表，仅更新技能显示
            self.supporter_skill_vars[index].set(skill)
            
            # 更新数据
            self.update_card_deck()
            
            supporter_window.destroy()
        
        # 按钮区域
        button_frame = ttk.Frame(supporter_window)
        button_frame.grid(row=2, column=0, columnspan=2, pady=10)
        
        ttk.Button(button_frame, text="确定", command=on_ok).pack(side=tk.LEFT, padx=20)
        ttk.Button(button_frame, text="取消", command=supporter_window.destroy).pack(side=tk.LEFT, padx=20)
    
    def update_card_deck(self):
        """更新卡组数据"""
        # 获取主训练师数据
        main_trainer_name = self.main_trainer_combobox.get()
        main_trainer_skill = self.main_trainer_skill_var.get()
        main_trainer_level = self.main_trainer_level_var.get()
        
        # 获取支援卡数据
        supporters = []
        for i in range(5):
            if i < len(self.supporter_comboboxes):
                supporters.append({
                    "name": self.supporter_comboboxes[i].get(),
                    "skill": self.supporter_skill_vars[i].get(),
                    "level": self.supporter_level_vars[i].get()
                })
        
        # 获取战术
        strategy = self.strategy_var.get()
        
        # 更新卡组数据
        card_deck = {
            "main_trainer": {
                "name": main_trainer_name if main_trainer_name != "自定义" else "自定义训练师",
                "skill": main_trainer_skill,
                "level": main_trainer_level
            },
            "supporters": supporters,
            "strategy": strategy
        }
        
        self.data_manager.set_card_deck(card_deck)
        
        # 通知数据已更改
        self.on_data_changed()

class App:
    """主应用类，整合所有功能模块"""
    def __init__(self, root):
        self.root = root
        self.root.title("马娘自动养马系统 - 高级配置工具")
        self.root.geometry("1000x700")
        
        # 创建数据管理器
        self.data_manager = DataManager()
        
        # 当前打开的文件路径
        self.current_file_path = None
        
        # 创建UI组件
        self.create_widgets()
        
        # 设置窗口关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def create_widgets(self):
        """创建界面组件"""
        # 创建菜单栏
        self.create_menu()
        
        # 创建主框架
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 创建选项卡控件
        self.tab_control = ttk.Notebook(main_frame)
        self.tab_control.pack(fill=tk.BOTH, expand=True)
        
        # 创建各个功能选项卡
        self.create_tabs()
        
        # 创建底部状态栏
        self.create_status_bar()
    
    def create_menu(self):
        """创建菜单栏"""
        menubar = tk.Menu(self.root)
        
        # 文件菜单
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="新建", command=self.new_file)
        file_menu.add_command(label="打开", command=self.open_file)
        file_menu.add_command(label="保存", command=self.save_file)
        file_menu.add_command(label="另存为", command=self.save_file_as)
        file_menu.add_separator()
        file_menu.add_command(label="导出为训练计划", command=self.export_training_plan)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.on_closing)
        menubar.add_cascade(label="文件", menu=file_menu)
        
        # 工具菜单
        tools_menu = tk.Menu(menubar, tearoff=0)
        tools_menu.add_command(label="运行养马脚本", command=self.run_script, state=tk.NORMAL if UMA_MODULE_AVAILABLE else tk.DISABLED)
        menubar.add_cascade(label="工具", menu=tools_menu)
        
        # 帮助菜单
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="关于", command=self.show_about)
        menubar.add_cascade(label="帮助", menu=help_menu)
        
        # 设置菜单栏
        self.root.config(menu=menubar)
    
    def create_tabs(self):
        """创建各个功能选项卡"""
        # 创建Tab1: 马娘配置
        character_tab = ttk.Frame(self.tab_control)
        self.tab_control.add(character_tab, text="马娘配置")
        self.character_frame = CharacterFrame(character_tab, self.data_manager, self.on_data_changed)
        self.character_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 创建Tab2: 比赛日程
        race_tab = ttk.Frame(self.tab_control)
        self.tab_control.add(race_tab, text="比赛日程")
        self.race_frame = RaceScheduleFrame(race_tab, self.data_manager, self.on_data_changed)
        self.race_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 创建Tab3: 训练计划
        training_tab = ttk.Frame(self.tab_control)
        self.tab_control.add(training_tab, text="训练计划")
        self.training_frame = TrainingPlanFrame(training_tab, self.data_manager, self.on_data_changed)
        self.training_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 创建Tab4: 卡组配置
        card_tab = ttk.Frame(self.tab_control)
        self.tab_control.add(card_tab, text="卡组配置")
        self.card_frame = CardDeckFrame(card_tab, self.data_manager, self.on_data_changed)
        self.card_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
    
    def create_status_bar(self):
        """创建底部状态栏"""
        self.status_var = tk.StringVar(value="就绪")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def on_data_changed(self):
        """当数据更改时触发"""
        self.status_var.set("数据已更改")
        if self.current_file_path:
            self.root.title(f"马娘自动养马系统 - 高级配置工具 - {os.path.basename(self.current_file_path)}*")
        else:
            self.root.title("马娘自动养马系统 - 高级配置工具 - 未命名*")
    
    def new_file(self):
        """新建文件"""
        # 检查是否需要保存
        if self.status_var.get() == "数据已更改":
            result = messagebox.askyesnocancel("保存", "是否保存当前文件？")
            if result is None:  # 取消
                return
            if result:  # 是
                if not self.save_file():
                    return
        
        # 创建新数据
        self.data_manager = DataManager()
        
        # 更新各个界面
        self.character_frame.data_manager = self.data_manager
        self.character_frame.load_character_data()
        
        self.race_frame.data_manager = self.data_manager
        self.race_frame.load_race_schedule()
        
        self.training_frame.data_manager = self.data_manager
        self.training_frame.load_training_plan()
        
        self.card_frame.data_manager = self.data_manager
        self.card_frame.load_card_deck()
        
        # 更新状态
        self.current_file_path = None
        self.status_var.set("就绪")
        self.root.title("马娘自动养马系统 - 高级配置工具")
    
    def open_file(self):
        """打开文件"""
        # 检查是否需要保存
        if self.status_var.get() == "数据已更改":
            result = messagebox.askyesnocancel("保存", "是否保存当前文件？")
            if result is None:  # 取消
                return
            if result:  # 是
                if not self.save_file():
                    return
        
        # 打开文件对话框
        file_path = filedialog.askopenfilename(
            title="打开文件",
            filetypes=[("JSON文件", "*.json"), ("所有文件", "*.*")]
        )
        
        if file_path:
            # 尝试加载文件
            if self.data_manager.load_data(file_path):
                # 更新各个界面
                self.character_frame.load_character_data()
                self.race_frame.load_race_schedule()
                self.training_frame.load_training_plan()
                self.card_frame.load_card_deck()
                
                # 更新状态
                self.current_file_path = file_path
                self.status_var.set("就绪")
                self.root.title(f"马娘自动养马系统 - 高级配置工具 - {os.path.basename(file_path)}")
            else:
                messagebox.showerror("错误", "加载文件失败")
    
    def save_file(self):
        """保存文件"""
        if not self.current_file_path:
            return self.save_file_as()
        
        if self.data_manager.save_data(self.current_file_path):
            self.status_var.set("就绪")
            self.root.title(f"马娘自动养马系统 - 高级配置工具 - {os.path.basename(self.current_file_path)}")
            return True
        else:
            messagebox.showerror("错误", "保存文件失败")
            return False
    
    def save_file_as(self):
        """另存为文件"""
        file_path = filedialog.asksaveasfilename(
            title="另存为",
            defaultextension=".json",
            filetypes=[("JSON文件", "*.json"), ("所有文件", "*.*")]
        )
        
        if file_path:
            self.current_file_path = file_path
            return self.save_file()
        
        return False
    
    def export_training_plan(self):
        """导出为训练计划格式"""
        # 导出数据
        training_plan_data = self.data_manager.export_to_training_plan()
        
        # 选择保存路径
        file_path = filedialog.asksaveasfilename(
            title="导出训练计划",
            defaultextension=".json",
            filetypes=[("JSON文件", "*.json"), ("所有文件", "*.*")]
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(training_plan_data, f, ensure_ascii=False, indent=4)
                messagebox.showinfo("成功", f"训练计划已导出到 {file_path}")
            except Exception as e:
                messagebox.showerror("错误", f"导出失败: {e}")
    
    def run_script(self):
        """运行养马脚本"""
        if not UMA_MODULE_AVAILABLE:
            messagebox.showerror("错误", "未能导入umamusume_auto模块，无法运行养马脚本")
            return
        
        # 保存当前数据
        if self.status_var.get() == "数据已更改":
            result = messagebox.askyesno("保存", "是否保存当前配置？")
            if result:
                if not self.save_file():
                    messagebox.showinfo("提示", "将使用未保存的配置运行脚本")
        
        # 导出为训练计划
        training_plan_data = self.data_manager.export_to_training_plan()
        
        # 保存临时训练计划文件
        temp_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "temp_training_plan.json")
        try:
            with open(temp_file, 'w', encoding='utf-8') as f:
                json.dump(training_plan_data, f, ensure_ascii=False, indent=4)
        except Exception as e:
            messagebox.showerror("错误", f"保存临时文件失败: {e}")
            return
        
        # 启动脚本
        messagebox.showinfo("提示", "即将启动养马脚本，请确保游戏窗口已打开并处于主界面")
        
        try:
            uma_auto = UmaMusumeAuto()
            uma_auto.run(temp_file)
        except Exception as e:
            messagebox.showerror("错误", f"运行脚本失败: {e}")
    
    def show_about(self):
        """显示关于对话框"""
        messagebox.showinfo(
            "关于",
            "马娘自动养马系统 - 高级配置工具\n\n"+
            "版本: 1.0\n"+
            "功能: 提供马娘选择、比赛配置、训练计划管理和卡组配置等功能\n"+
            "作者: Trae Builder"
        )
    
    def on_closing(self):
        """关闭窗口时触发"""
        # 检查是否需要保存
        if self.status_var.get() == "数据已更改":
            result = messagebox.askyesnocancel("保存", "是否保存当前文件？")
            if result is None:  # 取消
                return
            if result:  # 是
                if not self.save_file():
                    return
        
        # 关闭窗口
        self.root.destroy()

# 应用入口点
if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()