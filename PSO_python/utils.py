# -*- coding: utf-8 -*-
"""
工具函數模組 (Utilities Module)
=====================================
功能: 提供通用的工具函數
- EV 生成和初始化
- 事件生成
- 數據驗證
- 模擬參數檢查
"""

import config
import random
from ev import EV
from event import LoadReductionEvent, EventManager


def generate_ev_fleet(num_evs, seed=None):
    """
    生成電動車隊
    
    功能:
        根據配置參數隨機生成 EV 物件
        EV 的到達、離開、SOC 等參數根據分佈隨機生成
    
    參數:
        num_evs (int): 要生成的 EV 數量
        seed (int): 隨機種子，用於複現結果
    
    返回:
        list: 生成的 EV 對象列表
    
    示例:
        evs = generate_ev_fleet(50, seed=42)
    """
    if seed is not None:
        random.seed(seed)
    
    evs = []
    
    for ev_id in range(1, num_evs + 1):
        # 隨機生成到達時間
        arrival_time = random.uniform(
            config.EV_ARRIVAL_TIME_START,
            config.EV_ARRIVAL_TIME_END
        )
        
        # 隨機生成停留時間
        stay_duration = random.uniform(
            config.EV_STAY_DURATION * 0.5,
            config.EV_STAY_DURATION * 1.5
        )
        
        departure_time = min(arrival_time + stay_duration, config.SIMULATION_HOUR)
        
        # 隨機生成初始 SOC
        initial_soc = random.uniform(
            config.EV_INITIAL_SOC_MIN,
            config.EV_INITIAL_SOC_MAX
        )
        
        # 隨機生成目標 SOC (必須大於初始 SOC)
        soc_target = random.uniform(
            max(config.EV_TARGET_SOC_MIN, initial_soc + 0.1),
            config.EV_TARGET_SOC_MAX
        )
        
        # 隨機生成電池容量 (±20%)
        battery_capacity = config.EV_BATTERY_CAPACITY * random.uniform(0.8, 1.2)
        
        # 隨機生成最大充電功率 (±20%)
        max_charging_power = config.EV_MAX_CHARGING_POWER * random.uniform(0.8, 1.2)
        
        # 創建 EV 對象
        ev = EV(
            ev_id=ev_id,
            arrival_time=arrival_time,
            departure_time=departure_time,
            initial_soc=initial_soc,
            soc_target=soc_target,
            battery_capacity=battery_capacity,
            max_charging_power=max_charging_power
        )
        
        evs.append(ev)
    
    return evs


def create_event_manager_with_events(event_list=None):
    """
    創建事件管理器並添加事件
    
    參數:
        event_list (list): 事件列表，為 None 則使用默認配置
                         每個事件為 (event_type, trigger_time, **kwargs) 的元組
    
    返回:
        EventManager: 配置好的事件管理器對象
    
    示例:
        # 使用默認配置
        em = create_event_manager_with_events()
        
        # 自定義事件
        events = [
            ('load_reduction', 10, {'affected_bus': 34, 'original_power': 300, 'reduced_power': 200})
        ]
        em = create_event_manager_with_events(events)
    """
    em = EventManager()
    
    if event_list is None:
        # 使用配置中的默認事件
        event_list = [
            ('load_reduction', config.EVENT_TIME, {
                'affected_bus': config.BUS_EV,
                'original_power': config.INITIAL_POWER,
                'reduced_power': config.REDUCED_POWER
            })
        ]
    
    # 添加事件
    event_id = 1
    for event_info in event_list:
        event_type = event_info[0]
        trigger_time = event_info[1]
        kwargs = event_info[2] if len(event_info) > 2 else {}
        
        if event_type == 'load_reduction':
            event = LoadReductionEvent(
                event_id=event_id,
                trigger_time=trigger_time,
                affected_bus=kwargs.get('affected_bus', config.BUS_EV),
                original_power=kwargs.get('original_power', config.INITIAL_POWER),
                reduced_power=kwargs.get('reduced_power', config.REDUCED_POWER),
                duration=kwargs.get('duration', None)
            )
            em.add_event(event)
            event_id += 1
    
    return em


def validate_simulation_parameters():
    """
    驗證模擬參數的合理性
    
    返回:
        bool: 所有參數是否有效
    """
    errors = []
    
    # 檢查功率參數
    if config.INITIAL_POWER <= 0:
        errors.append(u"INITIAL_POWER 必須大於 0")
    
    if config.REDUCED_POWER < 0 or config.REDUCED_POWER > config.INITIAL_POWER:
        errors.append(u"REDUCED_POWER 必須在 [0, INITIAL_POWER] 之間")
    
    # 檢查時間參數
    if config.TIME_STEP <= 0:
        errors.append(u"TIME_STEP 必須大於 0")
    
    if config.SIMULATION_HOUR <= 0:
        errors.append(u"SIMULATION_HOUR 必須大於 0")
    
    if config.EVENT_TIME < 0 or config.EVENT_TIME > config.SIMULATION_HOUR:
        errors.append(u"EVENT_TIME 必須在 [0, SIMULATION_HOUR] 之間")
    
    # 檢查 EV 參數
    if config.EV_BATTERY_CAPACITY <= 0:
        errors.append(u"EV_BATTERY_CAPACITY 必須大於 0")
    
    if config.EV_MAX_CHARGING_POWER <= 0:
        errors.append(u"EV_MAX_CHARGING_POWER 必須大於 0")
    
    if not (0 <= config.EV_INITIAL_SOC_MIN <= 1):
        errors.append(u"EV_INITIAL_SOC_MIN 必須在 [0, 1] 之間")
    
    if not (0 <= config.EV_INITIAL_SOC_MAX <= 1):
        errors.append(u"EV_INITIAL_SOC_MAX 必須在 [0, 1] 之間")
    
    if config.EV_INITIAL_SOC_MIN > config.EV_INITIAL_SOC_MAX:
        errors.append(u"EV_INITIAL_SOC_MIN 不能大於 EV_INITIAL_SOC_MAX")
    
    # 檢查 EV 到達/離開時間
    if config.EV_ARRIVAL_TIME_START < 0:
        errors.append(u"EV_ARRIVAL_TIME_START 必須非負")
    
    if config.EV_ARRIVAL_TIME_END > config.SIMULATION_HOUR:
        errors.append(u"EV_ARRIVAL_TIME_END 不能超過 SIMULATION_HOUR")
    
    if config.EV_ARRIVAL_TIME_START >= config.EV_ARRIVAL_TIME_END:
        errors.append(u"EV_ARRIVAL_TIME_START 必須小於 EV_ARRIVAL_TIME_END")
    
    # 檢查電壓限制
    if config.MIN_BUS_VOLTAGE >= config.MAX_BUS_VOLTAGE:
        errors.append(u"MIN_BUS_VOLTAGE 必須小於 MAX_BUS_VOLTAGE")
    
    # 打印錯誤信息
    if errors:
        print(u"\n[錯誤] 模擬參數驗證失敗:")
        for error in errors:
            print(u"  - " + error)
        return False
    else:
        print(u"[成功] 所有模擬參數驗證通過")
        return True


def print_simulation_config():
    """
    打印模擬配置信息
    """
    print(u'\n' + u'='*60)
    print(u'模擬配置信息')
    print(u'='*60)
    print(u'IEEE 33 Bus 配電系統')
    print(u'  - EV 充電站母線: Bus %d' % config.BUS_EV)
    print(u'  - 基礎電壓: %.2f kV' % config.BASE_VOLTAGE)
    print(u'  - 基礎功率: %.2f MVA' % config.BASE_POWER)
    
    print(u'\n充電站功率配置')
    print(u'  - 初始功率: %.0f kW' % config.INITIAL_POWER)
    print(u'  - 降載後功率: %.0f kW' % config.REDUCED_POWER)
    print(u'  - 功率損失: %.0f kW' % (config.INITIAL_POWER - config.REDUCED_POWER))
    
    print(u'\n事件配置')
    print(u'  - 事件類型: %s' % config.EVENT_TYPE)
    print(u'  - 事件發生時間: 第 %d 小時' % config.EVENT_TIME)
    
    print(u'\n模擬時間配置')
    print(u'  - 時間步長: %d 小時' % config.TIME_STEP)
    print(u'  - 模擬時長: %d 小時' % config.SIMULATION_HOUR)
    print(u'  - 總時間步數: %d' % config.TOTAL_TIME_STEPS)
    
    print(u'\nEV 參數配置')
    print(u'  - 電池容量: %.1f kWh' % config.EV_BATTERY_CAPACITY)
    print(u'  - 最大充電功率: %.1f kW' % config.EV_MAX_CHARGING_POWER)
    print(u'  - 充電效率: %.2f%%' % (config.CHARGING_EFFICIENCY * 100))
    print(u'  - 初始 SOC 範圍: [%.1f%%, %.1f%%]' % 
          (config.EV_INITIAL_SOC_MIN * 100, config.EV_INITIAL_SOC_MAX * 100))
    print(u'  - 目標 SOC 範圍: [%.1f%%, %.1f%%]' % 
          (config.EV_TARGET_SOC_MIN * 100, config.EV_TARGET_SOC_MAX * 100))
    
    print(u'\n控制策略配置')
    print(u'  - 當前策略: %s' % config.CONTROL_STRATEGY)
    print(u'  - 可用策略: equal_sharing, priority, pso, mpc, rl')
    
    print(u'\n輸出配置')
    print(u'  - 輸出目錄: %s' % config.OUTPUT_DIR)
    print(u'  - 輸出文件名: %s' % config.OUTPUT_FILENAME)
    print(u'  - 日誌級別: %s' % config.LOGGER_LEVEL)
    print(u'='*60 + u'\n')


def get_time_steps():
    """
    獲取所有模擬時間步
    
    返回:
        list: 時間步列表 [0, 1, 2, ..., SIMULATION_HOUR]
    
    示例:
        times = get_time_steps()  # [0, 1, 2, ..., 24]
    """
    return [i * config.TIME_STEP for i in range(int(config.TOTAL_TIME_STEPS))]


def format_power(power_kw):
    """
    格式化功率值為易讀的字符串
    
    參數:
        power_kw (float): 功率值 (kW)
    
    返回:
        str: 格式化後的字符串
    
    示例:
        print(format_power(1500))  # '1.5 MW'
        print(format_power(50))    # '50 kW'
    """
    if power_kw >= 1000:
        return u'%.2f MW' % (power_kw / 1000.0)
    else:
        return u'%.1f kW' % power_kw


def format_energy(energy_kwh):
    """
    格式化能量值為易讀的字符串
    
    參數:
        energy_kwh (float): 能量值 (kWh)
    
    返回:
        str: 格式化後的字符串
    
    示例:
        print(format_energy(1000))  # '1.0 MWh'
        print(format_energy(50))    # '50 kWh'
    """
    if energy_kwh >= 1000:
        return u'%.2f MWh' % (energy_kwh / 1000.0)
    else:
        return u'%.1f kWh' % energy_kwh


def format_soc(soc):
    """
    格式化 SOC 值為百分比字符串
    
    參數:
        soc (float): SOC 值 [0, 1]
    
    返回:
        str: 格式化後的字符串
    
    示例:
        print(format_soc(0.75))  # '75.00%'
    """
    return u'%.2f%%' % (soc * 100)
