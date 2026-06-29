# -*- coding: utf-8 -*-
"""
測試和演示腳本 (Test & Demo Script)
=====================================
功能: 展示不同模塊的使用方式和測試各個功能
"""

import config
from ev import EV
from charging_station import ChargingStation
from psse_interface import PSSEInterface
from event import EventManager, LoadReductionEvent
from controller import create_controller
from logger import Logger
import utils


def demo_ev_model():
    """
    演示 EV 模型的基本用法
    """
    print(u'\n' + u'='*60)
    print(u'[演示] EV 模型')
    print(u'='*60)
    
    # 創建 EV
    ev = EV(
        ev_id=1,
        arrival_time=6.0,
        departure_time=10.0,
        initial_soc=0.3,
        soc_target=0.9,
        battery_capacity=60.0,
        max_charging_power=50.0
    )
    
    print(u'創建的 EV: %s' % ev)
    print(u'\nEV 詳細信息:')
    for key, value in ev.get_info().items():
        print(u'  %s: %s' % (key, value))
    
    # 模擬充電過程
    print(u'\n充電過程模擬 (1 小時):')
    ev.set_charging_power(40.0)
    print(u'  設置充電功率: 40.0 kW')
    print(u'  設置前 SOC: %.2f' % ev.soc)
    
    ev.update_soc(time_step=1.0)
    print(u'  更新後 SOC: %.2f' % ev.soc)
    print(u'  已充電能量: %.2f kWh' % ev.energy_charged)
    print(u'  需要充電能量: %.2f kWh' % ev.get_remaining_energy())


def demo_charging_station():
    """
    演示充電站模型的基本用法
    """
    print(u'\n' + u'='*60)
    print(u'[演示] 充電站模型')
    print(u'='*60)
    
    # 創建充電站
    station = ChargingStation(
        bus_number=34,
        available_power=300.0,
        strategy='equal_sharing'
    )
    
    print(u'創建的充電站: %s' % station)
    
    # 添加 EV
    print(u'\n添加 EV...')
    for i in range(5):
        ev = EV(
            ev_id=i+1,
            arrival_time=6.0 + i*0.5,
            departure_time=10.0 + i*0.5,
            initial_soc=0.2 + i*0.1,
            soc_target=0.9,
            battery_capacity=60.0,
            max_charging_power=50.0
        )
        station.add_ev(ev)
    
    print(u'已添加 %d 台 EV' % len(station.connected_evs))
    
    # 執行功率分配
    print(u'\n執行功率分配 (平均分配策略):')
    dispatch_result = station.dispatch(current_time=6.5)
    for ev_id, power in dispatch_result.items():
        print(u'  EV %d: %.1f kW' % (ev_id, power))
    
    # 查詢充電站狀態
    print(u'\n充電站狀態:')
    info = station.get_station_info()
    for key, value in info.items():
        print(u'  %s: %s' % (key, value))
    
    # 更新充電站
    print(u'\n更新充電站狀態 (1 小時後):')
    station.update(current_time=7.5, time_step=1.0)
    print(u'總負載: %.1f kW' % station.get_total_load())
    print(u'連接 EV 數: %d' % len(station.connected_evs))


def demo_psse_interface():
    """
    演示 PSSE 接口的基本用法
    """
    print(u'\n' + u'='*60)
    print(u'[演示] PSSE 接口')
    print(u'='*60)
    
    # 創建 PSSE 接口
    psse = PSSEInterface(power_flow_type='AC')
    print(u'創建的 PSSE 接口: %s' % psse)
    
    # 加載算例
    print(u'\n加載 IEEE 33 Bus 算例...')
    if psse.load_case():
        print(u'✓ 算例加載成功')
    
    # 更新負載
    print(u'\n更新 Bus 34 的負載:')
    psse.update_load(bus_id=34, load_mw=0.3)
    print(u'  已更新負載為 0.3 MW')
    
    # 執行潮流計算
    print(u'\n執行潮流計算...')
    if psse.run_powerflow():
        print(u'✓ 潮流計算成功')
    
    # 查詢系統狀態
    print(u'\n查詢系統狀態:')
    
    # 母線電壓
    voltage = psse.get_bus_voltage(34)
    if voltage:
        print(u'\n  Bus 34 電壓:')
        print(u'    電壓 (p.u.): %.4f' % voltage['voltage_pu'])
        print(u'    電壓 (kV): %.2f' % voltage['voltage_kv'])
        print(u'    狀態: %s' % voltage['status'])
    
    # 線路負載
    loading = psse.get_line_loading(33, 34)
    if loading:
        print(u'\n  線路 (33-34) 負載:')
        print(u'    負載率: %.2f%%' % (loading['loading_rate'] * 100))
        print(u'    功率流 (MVA): %.2f' % loading['power_flow_mva'])
        print(u'    狀態: %s' % loading['status'])
    
    # 系統損耗
    loss = psse.get_total_loss()
    if loss:
        print(u'\n  系統損耗:')
        print(u'    有功損耗 (MW): %.6f' % loss['loss_mw'])
        print(u'    損耗率: %.4f%%' % loss['loss_rate'])
    
    # 變壓器負載
    transformer_loading = psse.get_transformer_loading('T1')
    if transformer_loading:
        print(u'\n  變壓器 T1 負載:')
        print(u'    負載率: %.2f%%' % (transformer_loading['loading_rate'] * 100))
        print(u'    狀態: %s' % transformer_loading['status'])
    
    # 關閉算例
    psse.close_case()
    print(u'\n✓ 算例已關閉')


def demo_event_management():
    """
    演示事件管理的基本用法
    """
    print(u'\n' + u'='*60)
    print(u'[演示] 事件管理')
    print(u'='*60)
    
    # 創建事件管理器
    em = EventManager()
    print(u'創建事件管理器')
    
    # 添加事件
    print(u'\n添加事件:')
    
    event1 = LoadReductionEvent(
        event_id=1,
        trigger_time=10.0,
        affected_bus=34,
        original_power=300,
        reduced_power=200,
        duration=2.0
    )
    em.add_event(event1)
    print(u'  事件 1: %s' % event1)
    
    event2 = LoadReductionEvent(
        event_id=2,
        trigger_time=15.0,
        affected_bus=34,
        original_power=300,
        reduced_power=150,
        duration=None
    )
    em.add_event(event2)
    print(u'  事件 2: %s' % event2)
    
    # 更新事件狀態
    print(u'\n事件狀態更新:')
    for time in [9.0, 10.0, 11.0, 12.0, 13.0, 15.0, 17.0]:
        newly_triggered = em.update(time)
        active_events = em.get_active_events()
        
        print(u'  時刻 %.1f: 活躍事件 = %d' % (time, len(active_events)), end='')
        if newly_triggered:
            print(u' (新觸發: %d)' % len(newly_triggered))
        else:
            print()
    
    # 查詢事件信息
    print(u'\n事件信息:')
    for event in em.events:
        info = event.get_info()
        print(u'  %s' % event)


def demo_controller():
    """
    演示控制策略的基本用法
    """
    print(u'\n' + u'='*60)
    print(u'[演示] 控制策略')
    print(u'='*60)
    
    # 創建充電站
    station = ChargingStation(34, 300.0)
    
    # 添加 EV
    for i in range(4):
        ev = EV(
            ev_id=i+1,
            arrival_time=6.0,
            departure_time=12.0,
            initial_soc=0.2 + i*0.1,
            soc_target=0.9,
            battery_capacity=60.0,
            max_charging_power=50.0
        )
        station.add_ev(ev)
    
    # 創建控制器
    print(u'創建控制器 (平均分配策略)')
    controller = create_controller(station, 'equal_sharing')
    print(u'控制器: %s' % controller)
    
    # 執行控制
    print(u'\n執行控制 (時刻 6.0 小時):')
    result = controller.execute(current_time=6.0)
    for ev_id, power in result.items():
        print(u'  EV %d 分配功率: %.1f kW' % (ev_id, power))


def demo_logger():
    """
    演示日誌記錄的基本用法
    """
    print(u'\n' + u'='*60)
    print(u'[演示] 日誌記錄')
    print(u'='*60)
    
    # 創建日誌記錄器
    logger = Logger(level='INFO')
    print(u'創建日誌記錄器: %s' % logger)
    
    # 創建系統組件
    station = ChargingStation(34, 300.0)
    psse = PSSEInterface()
    psse.load_case()
    
    # 添加一些 EV
    for i in range(3):
        ev = EV(i+1, 6.0, 12.0, 0.3, 0.9)
        station.add_ev(ev)
    
    # 記錄多個時間步
    print(u'\n記錄模擬數據...')
    for time in [6.0, 7.0, 8.0, 9.0]:
        # 更新系統狀態
        station.dispatch(time)
        psse.update_load(34, 0.3)
        psse.run_powerflow()
        
        # 記錄數據
        logger.record_timestep(time, station, psse)
        print(u'  時刻 %.1f: 已記錄' % time)
    
    # 獲取統計信息
    print(u'\n模擬結果統計:')
    stats = logger.get_statistics()
    print(u'  模擬時長: %.0f 小時' % stats.get('simulation_time', 0))
    print(u'  平均 EV 負載: %.2f kW' % stats.get('avg_ev_load', 0))
    print(u'  平均 SOC: %.2f%%' % (stats.get('avg_soc', 0) * 100))


def demo_utils():
    """
    演示工具函數的基本用法
    """
    print(u'\n' + u'='*60)
    print(u'[演示] 工具函數')
    print(u'='*60)
    
    # 生成 EV 隊伍
    print(u'生成 EV 隊伍...')
    evs = utils.generate_ev_fleet(num_evs=10, seed=42)
    print(u'✓ 生成了 %d 台 EV' % len(evs))
    
    print(u'\nEV 隊伍樣本:')
    for i, ev in enumerate(evs[:3]):
        print(u'  %s' % ev)
    
    # 創建事件管理器
    print(u'\n創建事件管理器...')
    em = utils.create_event_manager_with_events()
    print(u'✓ 已配置 %d 個事件' % len(em.events))
    for event in em.events:
        print(u'  %s' % event)
    
    # 驗證參數
    print(u'\n驗證配置參數...')
    utils.validate_simulation_parameters()
    
    # 格式化函數
    print(u'\n格式化函數示例:')
    print(u'  功率: %s' % utils.format_power(1500))
    print(u'  功率: %s' % utils.format_power(50))
    print(u'  能量: %s' % utils.format_energy(1000))
    print(u'  能量: %s' % utils.format_energy(50))
    print(u'  SOC: %s' % utils.format_soc(0.75))


def run_all_demos():
    """
    運行所有演示
    """
    print(u'\n' + u'#'*60)
    print(u'# EV 充電站模擬系統 - 功能演示')
    print(u'#'*60)
    
    # 運行各個演示
    demo_ev_model()
    demo_charging_station()
    demo_psse_interface()
    demo_event_management()
    demo_controller()
    demo_logger()
    demo_utils()
    
    print(u'\n' + u'#'*60)
    print(u'# 演示完成')
    print(u'#'*60 + u'\n')


def run_single_demo(demo_name):
    """
    運行單個演示
    
    參數:
        demo_name (str): 演示名稱，可選值:
            - 'ev': EV 模型演示
            - 'station': 充電站演示
            - 'psse': PSSE 接口演示
            - 'event': 事件管理演示
            - 'controller': 控制策略演示
            - 'logger': 日誌記錄演示
            - 'utils': 工具函數演示
            - 'all': 運行所有演示
    """
    demos = {
        'ev': demo_ev_model,
        'station': demo_charging_station,
        'psse': demo_psse_interface,
        'event': demo_event_management,
        'controller': demo_controller,
        'logger': demo_logger,
        'utils': demo_utils,
        'all': run_all_demos
    }
    
    if demo_name in demos:
        demos[demo_name]()
    else:
        print(u"[錯誤] 未知的演示名稱: %s" % demo_name)
        print(u"可用的演示: %s" % ', '.join(demos.keys()))


if __name__ == '__main__':
    # 運行所有演示
    run_all_demos()
    
    # 或運行單個演示 (取消下面的註釋)
    # run_single_demo('ev')
    # run_single_demo('station')
    # run_single_demo('psse')
