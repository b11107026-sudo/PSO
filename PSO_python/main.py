# -*- coding: utf-8 -*-
"""
主程序 (Main Program)
=====================================
功能: 完整的 EV 充電站模擬流程
- 初始化系統
- 逐時間步進行模擬
- 處理事件
- 記錄結果
- 輸出統計

使用方式:
    python main.py
"""

import config
from ev import EV
from charging_station import ChargingStation
from psse_interface import PSSEInterface
from controller import create_controller
from event import EventManager, LoadReductionEvent
from logger import Logger
import utils


def main():
    """
    主程序入口
    
    流程:
        1. 驗證配置參數
        2. 打印配置信息
        3. 初始化系統組件
        4. 逐時間步執行模擬
        5. 處理事件
        6. 更新控制策略
        7. 記錄數據
        8. 保存結果
    """
    
    print(u'\n' + u'#'*60)
    print(u'# EV 充電站模擬系統')
    print(u'# 基於 IEEE 33 Bus 配電系統和 PSSE')
    print(u'#'*60)
    
    # ============================================================
    # 第 1 步: 驗證配置參數
    # ============================================================
    print(u'\n[1] 驗證配置參數...')
    if not utils.validate_simulation_parameters():
        print(u"[錯誤] 配置參數驗證失敗，程序退出")
        return False
    
    # ============================================================
    # 第 2 步: 打印配置信息
    # ============================================================
    print(u'\n[2] 打印配置信息...')
    utils.print_simulation_config()
    
    # ============================================================
    # 第 3 步: 初始化系統組件
    # ============================================================
    print(u'[3] 初始化系統組件...')
    
    # 3.1 初始化 PSSE 接口
    print(u'  - 初始化 PSSE 接口...')
    psse = PSSEInterface(
        case_path=config.PSSE_CASE_PATH,
        power_flow_type=config.POWER_FLOW_TYPE
    )
    if not psse.load_case():
        print(u"[錯誤] PSSE 算例加載失敗")
        return False
    print(u'    ✓ PSSE 接口初始化完成')
    
    # 3.2 初始化充電站
    print(u'  - 初始化充電站...')
    charging_station = ChargingStation(
        bus_number=config.BUS_EV,
        available_power=config.INITIAL_POWER,
        strategy=config.CONTROL_STRATEGY
    )
    print(u'    ✓ 充電站初始化完成')
    
    # 3.3 生成 EV 隊伍
    print(u'  - 生成 EV 隊伍...')
    num_evs = config.DEFAULT_EV_COUNT
    evs = utils.generate_ev_fleet(num_evs, seed=42)
    for ev in evs:
        charging_station.add_ev(ev)
    print(u'    ✓ 生成了 %d 台 EV' % len(evs))
    
    # 3.4 初始化事件管理器
    print(u'  - 初始化事件管理器...')
    event_manager = utils.create_event_manager_with_events()
    print(u'    ✓ 事件管理器初始化完成')
    for event in event_manager.events:
        print(u'      事件: %s' % event)
    
    # 3.5 初始化控制器
    print(u'  - 初始化控制器 (%s)...' % config.CONTROL_STRATEGY)
    controller = create_controller(charging_station, config.CONTROL_STRATEGY)
    print(u'    ✓ 控制器初始化完成: %s' % controller)
    
    # 3.6 初始化日誌記錄器
    print(u'  - 初始化日誌記錄器...')
    logger = Logger(level=config.LOGGER_LEVEL)
    print(u'    ✓ 日誌記錄器初始化完成')
    
    # ============================================================
    # 第 4 步: 逐時間步執行模擬
    # ============================================================
    print(u'\n[4] 開始模擬...')
    print(u'='*60)
    
    time_steps = utils.get_time_steps()
    
    for time_idx, current_time in enumerate(time_steps):
        logger.log(u'時刻: %d 小時' % int(current_time), 'DEBUG')
        
        # ============================================================
        # 4.1 更新事件狀態
        # ============================================================
        newly_triggered = event_manager.update(current_time)
        
        # 如果有新觸發的事件，執行相應動作
        for event in newly_triggered:
            logger.log(u'事件已觸發: %s' % event.event_type, 'WARNING')
            
            if event.event_type == 'load_reduction':
                new_power = event.parameters['reduced_power']
                charging_station.set_available_power(new_power)
                logger.log(u'充電站可用功率已更新: %.0f -> %.0f kW' % 
                         (event.parameters['original_power'], new_power), 'WARNING')
            elif event.event_type == 'load_increase':
                new_power = event.parameters['increased_power']
                charging_station.set_available_power(new_power)
                logger.log(u'充電站可用功率已更新: %.0f -> %.0f kW' % 
                         (event.parameters['original_power'], new_power), 'WARNING')
            elif event.event_type == 'bus_outage':
                charging_station.set_available_power(0.0)
                logger.log(u'母線失電事件已觸發，充電站已停電', 'WARNING')
        
        # 處理事件恢復
        for event in event_manager.get_recovered_events():
            logger.log(u'事件已恢復: %s' % event.event_type, 'INFO')
            if event.event_type in ('load_reduction', 'load_increase', 'bus_outage', 'line_outage'):
                charging_station.set_available_power(config.INITIAL_POWER)
        
        # ============================================================
        # 4.2 執行控制策略 (功率分配)
        # ============================================================
        dispatch_result = controller.execute(current_time, event_manager)
        
        # ============================================================
        # 4.3 更新 PSSE 中的負載
        # ============================================================
        total_ev_load = charging_station.get_total_load()
        total_ev_load_mw = total_ev_load / 1000.0
        psse.update_load(config.BUS_EV, total_ev_load_mw)
        
        # ============================================================
        # 4.4 執行潮流計算
        # ============================================================
        if not psse.run_powerflow():
            logger.log(u'潮流計算失敗，時刻 %d' % int(current_time), 'ERROR')
        
        # ============================================================
        # 4.5 更新充電站狀態
        # ============================================================
        charging_station.update(current_time, config.TIME_STEP)
        
        # ============================================================
        # 4.6 記錄數據
        # ============================================================
        logger.record_timestep(current_time, charging_station, psse, event_manager)
        
        # ============================================================
        # 4.7 輸出進度信息
        # ============================================================
        if time_idx % 4 == 0:  # 每 4 個小時輸出一次進度
            active_evs = charging_station.get_active_evs(current_time)
            avg_soc = (sum(ev.soc for ev in active_evs) / len(active_evs) * 100) if active_evs else 0
            print(u'時刻: %2d h | 連接 EV: %2d | 活躍 EV: %2d | '
                  u'負載: %6.1f kW | 平均 SOC: %5.1f%% | 可用功率: %6.1f kW' % 
                  (int(current_time), len(charging_station.connected_evs), 
                   len(active_evs), total_ev_load, avg_soc, 
                   charging_station.available_power))
    
    print(u'='*60)
    print(u'✓ 模擬完成')
    
    # ============================================================
    # 第 5 步: 保存結果
    # ============================================================
    print(u'\n[5] 保存結果...')
    
    if not logger.save_to_csv():
        print(u"[錯誤] 保存 CSV 失敗")
        return False
    
    # ============================================================
    # 第 6 步: 輸出統計信息
    # ============================================================
    print(u'\n[6] 輸出統計信息...')
    logger.print_summary()
    
    # ============================================================
    # 第 7 步: 關閉 PSSE
    # ============================================================
    print(u'[7] 清理資源...')
    psse.close_case()
    print(u'✓ 資源清理完成')
    
    print(u'\n' + u'#'*60)
    print(u'# 模擬完成！')
    print(u'#'*60 + u'\n')
    
    return True


def main_advanced():
    """
    高級用法示例: 自定義事件和控制策略
    
    功能: 演示如何自定義事件和控制策略
    """
    print(u'\n[高級用法] 自定義事件和控制策略示例')
    print(u'='*60)
    
    # 驗證參數
    if not utils.validate_simulation_parameters():
        return False
    
    # 初始化系統
    psse = PSSEInterface()
    psse.load_case()
    
    charging_station = ChargingStation(
        bus_number=config.BUS_EV,
        available_power=config.INITIAL_POWER,
        strategy=config.CONTROL_STRATEGY
    )
    
    # 生成 EV
    evs = utils.generate_ev_fleet(30, seed=123)
    for ev in evs:
        charging_station.add_ev(ev)
    
    # 自定義事件: 多個降載事件
    event_manager = EventManager()
    
    # 第 1 個事件: 第 10 小時降載
    event1 = LoadReductionEvent(
        event_id=1,
        trigger_time=10,
        affected_bus=config.BUS_EV,
        original_power=config.INITIAL_POWER,
        reduced_power=config.REDUCED_POWER,
        duration=2  # 持續 2 小時
    )
    event_manager.add_event(event1)
    
    # 第 2 個事件: 第 18 小時再次降載
    event2 = LoadReductionEvent(
        event_id=2,
        trigger_time=18,
        affected_bus=config.BUS_EV,
        original_power=config.INITIAL_POWER,
        reduced_power=150,  # 降至 150 kW
        duration=1  # 持續 1 小時
    )
    event_manager.add_event(event2)
    
    # 使用配置中的控制器
    controller = create_controller(charging_station, config.CONTROL_STRATEGY)
    
    # 日誌記錄
    logger = Logger()
    
    print(u'已配置 %d 個自定義事件' % len(event_manager.events))
    for event in event_manager.events:
        print(u'  - %s' % event)
    
    print(u'\n開始模擬...')
    time_steps = utils.get_time_steps()
    
    for current_time in time_steps:
        # 更新事件
        newly_triggered = event_manager.update(current_time)
        for event in newly_triggered:
            new_power = event.parameters['reduced_power']
            charging_station.set_available_power(new_power)
            print(u'[%2d h] 事件觸發: 功率 %.0f -> %.0f kW' % 
                  (int(current_time), event.parameters['original_power'], new_power))
        
        # 更新負載
        total_ev_load = charging_station.get_total_load()
        psse.update_load(config.BUS_EV, total_ev_load / 1000.0)
        
        # 潮流計算
        psse.run_powerflow()
        
        # 控制
        controller.execute(current_time, event_manager)
        
        # 更新
        charging_station.update(current_time, config.TIME_STEP)
        
        # 記錄
        logger.record_timestep(current_time, charging_station, psse, event_manager)
    
    # 保存結果
    logger.save_to_csv()
    logger.print_summary()
    
    # 清理
    psse.close_case()
    
    print(u'✓ 高級模擬完成')
    return True


if __name__ == '__main__':
    # 執行標準模擬
    success = main()
    
    # 可選: 執行高級模擬 (取消下面的註釋以運行)
    # success = main_advanced()
    
    # 返回狀態碼
    exit(0 if success else 1)
