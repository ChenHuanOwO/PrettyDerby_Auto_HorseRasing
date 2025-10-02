import os
import sys
import time
import logging
import configparser
import json
from datetime import datetime
import pyautogui
import cv2
import numpy as np

# 设置中文字体支持
pyautogui.FAILSAFE = True

# 创建日志配置
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("umamusume_auto.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class UmaMusumeAuto:
    def __init__(self):
        # 初始化配置
        self.config = self.load_config()
        # 初始化资源路径
        self.resource_path = "resources"
        # 初始化数据路径
        self.data_path = "data"
        # 确保必要的目录存在
        self.ensure_directories()
        # 加载养马数据
        self.training_data = self.load_training_data()
        # 当前状态
        self.current_state = "unknown"
        # 全局暂停标志
        self.paused = False
        # 全局停止标志
        self.stopped = False
        
    def ensure_directories(self):
        """确保必要的目录存在"""
        for dir_path in [self.resource_path, self.data_path, "logs"]:
            if not os.path.exists(dir_path):
                os.makedirs(dir_path)
                logger.info(f"创建目录: {dir_path}")
    
    def load_config(self):
        """加载配置文件"""
        config = configparser.ConfigParser()
        config_file = "config.ini"
        
        if not os.path.exists(config_file):
            # 创建默认配置
            config['General'] = {
                'screen_resolution': '1920x1080',
                'confidence_threshold': '0.8',
                'click_delay': '0.5',
                'check_interval': '1.0'
            }
            
            config['Recognition'] = {
                'template_match_method': 'cv2.TM_CCOEFF_NORMED',
                'scale_factor': '1.0'
            }
            
            with open(config_file, 'w') as f:
                config.write(f)
            logger.info(f"创建默认配置文件: {config_file}")
        
        config.read(config_file)
        logger.info(f"加载配置文件: {config_file}")
        return config
    
    def load_training_data(self):
        """加载养马数据"""
        data_file = os.path.join(self.data_path, "training_plan.json")
        
        if not os.path.exists(data_file):
            # 创建示例数据文件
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
            
            # 确保data目录存在
            if not os.path.exists(self.data_path):
                os.makedirs(self.data_path)
                logger.info(f"创建目录: {self.data_path}")
                
            try:
                with open(data_file, 'w', encoding='utf-8') as f:
                    json.dump(example_data, f, ensure_ascii=False, indent=4)
                logger.info(f"创建示例养马数据文件: {data_file}")
                return example_data
            except Exception as e:
                logger.error(f"创建示例养马数据文件失败: {e}")
                # 返回默认数据
                return example_data
        
        try:
            with open(data_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            logger.info(f"加载养马数据: {data_file}")
            return data
        except json.JSONDecodeError as e:
            logger.error(f"养马数据文件格式错误: {e}")
            # 返回默认数据
            return {
                "training_plan": [],
                "attributes": {
                    "speed": 50,
                    "stamina": 40,
                    "power": 30,
                    "guts": 35,
                    "intelligence": 45
                },
                "skills": []
            }
        except Exception as e:
            logger.error(f"加载养马数据失败: {e}")
            # 返回默认数据
            return {
                "training_plan": [],
                "attributes": {
                    "speed": 50,
                    "stamina": 40,
                    "power": 30,
                    "guts": 35,
                    "intelligence": 45
                },
                "skills": []
            }
    
    def find_image(self, template_name, confidence=0.8):
        """在屏幕上寻找指定的图片模板"""
        template_path = os.path.join(self.resource_path, template_name)
        
        if not os.path.exists(template_path):
            logger.warning(f"模板图片不存在: {template_path}")
            return None
        
        try:
            # 获取屏幕截图
            screen = np.array(pyautogui.screenshot())
            screen_gray = cv2.cvtColor(screen, cv2.COLOR_RGB2GRAY)
            
            # 读取模板图片
            template = cv2.imread(template_path, 0)
            
            # 进行模板匹配
            result = cv2.matchTemplate(screen_gray, template, cv2.TM_CCOEFF_NORMED)
            min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
            
            if max_val >= confidence:
                # 计算中心点位置
                h, w = template.shape
                center_x = max_loc[0] + w // 2
                center_y = max_loc[1] + h // 2
                logger.info(f"找到图片: {template_name}, 置信度: {max_val:.2f}, 位置: ({center_x}, {center_y})")
                return (center_x, center_y)
            else:
                logger.debug(f"未找到图片: {template_name}, 最高置信度: {max_val:.2f} < {confidence}")
                return None
        except Exception as e:
            logger.error(f"图片识别出错: {e}")
            return None
    
    def click(self, x, y, delay=0.5):
        """模拟鼠标点击"""
        if self.paused or self.stopped:
            return
        
        try:
            pyautogui.moveTo(x, y, duration=0.2)
            pyautogui.click()
            logger.info(f"点击位置: ({x}, {y})")
            time.sleep(delay)
        except Exception as e:
            logger.error(f"点击操作出错: {e}")
    
    def detect_game_state(self):
        """检测当前游戏状态"""
        # 这里应该实现各种游戏状态的检测逻辑
        # 例如检测主界面、训练界面、比赛界面等
        
        # 示例逻辑
        if self.find_image("main_menu.png"):
            return "main_menu"
        elif self.find_image("training_menu.png"):
            return "training_menu"
        elif self.find_image("race_start.png"):
            return "race_start"
        elif self.find_image("character_status.png"):
            return "character_status"
        else:
            return "unknown"
    
    def process_main_menu(self):
        """处理主界面"""
        logger.info("处理主界面")
        # 在这里实现主界面的处理逻辑
        # 例如点击开始训练按钮
        
    def process_training_menu(self):
        """处理训练界面"""
        logger.info("处理训练界面")
        # 在这里实现训练界面的处理逻辑
        # 例如选择训练项目
        
    def process_race(self):
        """处理比赛界面"""
        logger.info("处理比赛界面")
        # 在这里实现比赛界面的处理逻辑
        # 例如跳过比赛或进行比赛操作
        
    def process_character_status(self):
        """处理角色状态界面"""
        logger.info("处理角色状态界面")
        # 在这里实现角色状态界面的处理逻辑
        # 例如查看属性、技能等
    
    def main_loop(self):
        """主循环"""
        logger.info("赛马娘自动养马脚本启动")
        
        try:
            while not self.stopped:
                if self.paused:
                    logger.info("脚本已暂停")
                    time.sleep(1)
                    continue
                
                # 检测当前游戏状态
                self.current_state = self.detect_game_state()
                logger.info(f"当前游戏状态: {self.current_state}")
                
                # 根据状态执行相应的处理逻辑
                if self.current_state == "main_menu":
                    self.process_main_menu()
                elif self.current_state == "training_menu":
                    self.process_training_menu()
                elif self.current_state == "race_start":
                    self.process_race()
                elif self.current_state == "character_status":
                    self.process_character_status()
                else:
                    # 未知状态，等待一段时间后重试
                    logger.warning(f"未知游戏状态: {self.current_state}")
                    time.sleep(float(self.config['General']['check_interval']))
                    
        except KeyboardInterrupt:
            logger.info("用户中断脚本")
        except Exception as e:
            logger.error(f"脚本运行出错: {e}")
        finally:
            logger.info("赛马娘自动养马脚本停止")
    
    def start(self):
        """启动脚本"""
        self.stopped = False
        self.main_loop()
    
    def pause(self):
        """暂停脚本"""
        self.paused = True
        logger.info("脚本已暂停")
    
    def resume(self):
        """恢复脚本"""
        self.paused = False
        logger.info("脚本已恢复")
    
    def stop(self):
        """停止脚本"""
        self.stopped = True
        logger.info("脚本已停止")

if __name__ == "__main__":
    # 创建主应用实例
    app = UmaMusumeAuto()
    # 启动脚本
    app.start()