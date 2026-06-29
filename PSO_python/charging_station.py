# -*- coding: utf-8 -*-
"""
充電站模型 (Charging Station Model)
=====================================
功能: 定義充電站的屬性和充電分配策略
- 充電站基本信息管理
- 連接 EV 管理
- 功率分配算法
- 充電站狀態追蹤
"""

import config
from ev import EV


class ChargingStation(object):
    """
    充電站類
    ============================================
    功能: 表示充電站，管理連接的 EV 和功率分配
    
    屬性:
        - bus_number: 所連接的母線編號 (int)
        - available_power: 可用功率 (kW)
        - connected_evs: 連接的電動車列表
        - current_dispatch_strategy: 當前分配策略
        
    方法:
        - add_ev(): 添加電動車
        - remove_ev(): 移除電動車
        - dispatch(): 進行功率分配
        - get_total_load(): 獲取總負載
        - update(): 更新所有 EV 狀態
    """
    
    def __init__(self, bus_number, available_power, strategy='equal_sharing'):
        """
        初始化充電站
        
        參數:
            bus_number (int): 充電站所連接的母線編號
            available_power (float): 可用功率 (kW)
            strategy (str): 功率分配策略, 默認為 'equal_sharing'
        """
        self.bus_number = bus_number
        self.available_power = available_power
        self.initial_available_power = available_power
        self.connected_evs = []  # 列表，存儲 EV 對象
        self.current_dispatch_strategy = strategy
        self.dispatch_history = []  # 記錄每次分配的歷史
    
    def add_ev(self, ev):
        """
        添加電動車到充電站
        
        參數:
            ev (EV): 電動車對象
        
        返回:
            bool: 是否成功添加
        """
        if isinstance(ev, EV):
            self.connected_evs.append(ev)
            return True
        else:
            return False
    
    def remove_ev(self, ev_id):
        """
        從充電站移除指定編號的電動車
        
        參數:
            ev_id (int): 要移除的電動車編號
        
        返回:
            bool: 是否成功移除
        """
        for i, ev in enumerate(self.connected_evs):
            if ev.id == ev_id:
                self.connected_evs.pop(i)
                return True
        return False
    
    def get_active_evs(self, current_time):
        """
        獲取在某時刻活躍的 EV (已到達且未完全充滿)
        
        參數:
            current_time (float): 當前時間 (小時)
        
        返回:
            list: 活躍的 EV 列表
        """
        active_evs = []
        for ev in self.connected_evs:
            if ev.arrival_time <= current_time < ev.departure_time:
                if ev.status == 'disconnected':
                    ev.status = 'idle'
                if ev.status != 'full':
                    active_evs.append(ev)
        return active_evs
    
    def set_available_power(self, power):
        """
        設置可用功率 (用於模擬降載事件)
        
        參數:
            power (float): 新的可用功率 (kW)
        """
        self.available_power = power
    
    def set_dispatch_strategy(self, strategy):
        """
        設置功率分配策略
        
        參數:
            strategy (str): 分配策略名稱
        """
        self.current_dispatch_strategy = strategy
    
    def get_ev_by_id(self, ev_id):
        """
        根據 ID 查詢 EV
        
        參數:
            ev_id (int): 電動車編號
        
        返回:
            EV or None: 找到的 EV 對象
        """
        for ev in self.connected_evs:
            if ev.id == ev_id:
                return ev
        return None
    
    def get_arrived_evs(self, current_time):
        """
        獲取已到達但尚未離開的 EV
        
        參數:
            current_time (float): 當前時間 (小時)
        
        返回:
            list: 已到達 EV 列表
        """
        arrived = []
        for ev in self.connected_evs:
            if ev.arrival_time <= current_time < ev.departure_time:
                if ev.status == 'disconnected':
                    ev.status = 'idle'
                arrived.append(ev)
        return arrived
    
    def get_waiting_evs(self, current_time):
        """
        獲取尚未到達的 EV
        
        參數:
            current_time (float): 當前時間 (小時)
        
        返回:
            list: 尚未到達的 EV 列表
        """
        return [ev for ev in self.connected_evs if current_time < ev.arrival_time]
    
    def dispatch(self, current_time, strategy=None):
        """
        執行功率分配策略
        
        功能:
            根據指定策略，將可用功率分配給連接的 EV
        
        參數:
            current_time (float): 當前時間 (小時)
            strategy (str): 分配策略，為 None 則使用默認策略
                - 'equal_sharing': 平均分配
                - 'priority': 優先級分配 (預留)
                - 'pso': PSO 優化分配 (預留)
                - 'mpc': MPC 控制分配 (預留)
                - 'rl': 強化學習分配 (預留)
        
        返回:
            dict: 分配結果，包含分配給每個 EV 的功率
        """
        if strategy is None:
            strategy = self.current_dispatch_strategy
        
        # 獲取所有活躍的 EV
        active_evs = self.get_active_evs(current_time)
        
        if not active_evs:
            # 沒有活躍的 EV，不進行分配
            return {}
        
        # 根據策略進行分配
        if strategy == 'equal_sharing':
            dispatch_result = self._dispatch_equal_sharing(active_evs)
        elif strategy == 'priority':
            dispatch_result = self._dispatch_priority(active_evs)
        elif strategy == 'pso':
            dispatch_result = self._dispatch_pso(active_evs)
        elif strategy == 'mpc':
            dispatch_result = self._dispatch_mpc(active_evs)
        elif strategy == 'rl':
            dispatch_result = self._dispatch_rl(active_evs)
        else:
            # 默認使用平均分配
            dispatch_result = self._dispatch_equal_sharing(active_evs)
        
        # 記錄分配歷史
        self.dispatch_history.append({
            'time': current_time,
            'strategy': strategy,
            'available_power': self.available_power,
            'result': dispatch_result
        })
        
        return dispatch_result
    
    def _dispatch_equal_sharing(self, active_evs):
        """
        平均分配策略
        
        策略描述:
            將可用功率平均分配給所有活躍的 EV
            如果某 EV 不需要全部分配功率，其剩餘功率不轉移給其他 EV
        
        參數:
            active_evs (list): 活躍的 EV 列表
        
        返回:
            dict: {ev_id: assigned_power}
        """
        dispatch_result = {}
        
        if not active_evs:
            return dispatch_result
        
        # 平均分配功率
        power_per_ev = self.available_power / len(active_evs)
        
        total_assigned = 0.0
        for ev in active_evs:
            # 設置充電功率
            assigned_power = ev.set_charging_power(power_per_ev)
            dispatch_result[ev.id] = assigned_power
            total_assigned += assigned_power
        
        return dispatch_result
    
    def _dispatch_priority(self, active_evs):
        """
        優先級分配策略 (預留介面，暫未實現)
        
        策略描述:
            根據 EV 的優先級進行分配
            優先級由到達時間、SOC 等因素決定
        
        參數:
            active_evs (list): 活躍的 EV 列表
        
        返回:
            dict: {ev_id: assigned_power}
        """
        # TODO: 實現優先級分配
        dispatch_result = {}
        for ev in active_evs:
            dispatch_result[ev.id] = 0.0
        return dispatch_result
    
    def _dispatch_pso(self, active_evs):
        """
        PSO 優化分配策略 (預留介面，暫未實現)
        
        策略描述:
            使用粒子群優化 (PSO) 算法進行功率分配優化
            目標: 最小化成本、損耗、電壓偏差等
        
        參數:
            active_evs (list): 活躍的 EV 列表
        
        返回:
            dict: {ev_id: assigned_power}
        """
        # TODO: 實現 PSO 分配
        dispatch_result = {}
        for ev in active_evs:
            dispatch_result[ev.id] = 0.0
        return dispatch_result
    
    def _dispatch_mpc(self, active_evs):
        """
        MPC (模型預測控制) 分配策略 (預留介面，暫未實現)
        
        策略描述:
            使用 MPC 進行多時間步預測和優化分配
        
        參數:
            active_evs (list): 活躍的 EV 列表
        
        返回:
            dict: {ev_id: assigned_power}
        """
        # TODO: 實現 MPC 分配
        dispatch_result = {}
        for ev in active_evs:
            dispatch_result[ev.id] = 0.0
        return dispatch_result
    
    def _dispatch_rl(self, active_evs):
        """
        強化學習 (RL) 分配策略 (預留介面，暫未實現)
        
        策略描述:
            使用強化學習模型進行自適應分配
        
        參數:
            active_evs (list): 活躍的 EV 列表
        
        返回:
            dict: {ev_id: assigned_power}
        """
        # TODO: 實現強化學習分配
        dispatch_result = {}
        for ev in active_evs:
            dispatch_result[ev.id] = 0.0
        return dispatch_result
    
    def update(self, current_time, time_step=config.TIME_STEP):
        """
        更新充電站狀態
        
        功能:
            1. 更新所有已到達 EV 的 SOC
            2. 清除已離開的 EV
        
        參數:
            current_time (float): 當前時間 (小時)
            time_step (float): 時間步長 (小時)
        """
        # 更新已到達 EV 的 SOC
        for ev in self.connected_evs:
            if current_time >= ev.arrival_time:
                ev.update_soc(time_step)
        
        # 清除已離開的 EV
        evs_to_remove = []
        for ev in self.connected_evs:
            if current_time >= ev.departure_time:
                ev.is_connected(current_time)
                evs_to_remove.append(ev.id)
        
        for ev_id in evs_to_remove:
            self.remove_ev(ev_id)
    
    def get_total_load(self):
        """
        獲取充電站當前總負載
        
        公式:
            total_load = Σ(ev.current_charging_power)
        
        返回:
            float: 總負載 (kW)
        """
        total_load = sum(ev.current_charging_power for ev in self.connected_evs)
        return total_load
    
    def get_total_energy_demand(self, active_evs=None):
        """
        獲取充電站所有活躍 EV 的總能量需求
        
        公式:
            total_demand = Σ(ev.get_remaining_energy())
        
        參數:
            active_evs (list): 要計算的 EV 列表，為 None 則計算所有已連接的 EV
        
        返回:
            float: 總能量需求 (kWh)
        """
        if active_evs is None:
            active_evs = self.connected_evs
        
        total_demand = sum(ev.get_remaining_energy() for ev in active_evs)
        return total_demand
    
    def get_station_info(self):
        """
        獲取充電站的所有信息 (用於日誌輸出)
        
        返回:
            dict: 包含充電站信息的字典
        """
        info = {
            'bus_number': self.bus_number,
            'available_power': self.available_power,
            'total_load': round(self.get_total_load(), 4),
            'connected_ev_count': len(self.connected_evs),
            'active_ev_count': len([ev for ev in self.connected_evs if ev.status != 'disconnected']),
            'strategy': self.current_dispatch_strategy,
            'total_energy_demand': round(self.get_total_energy_demand(), 4)
        }
        return info
    
    def __repr__(self):
        """
        充電站字符串表示
        
        返回:
            str: 充電站信息的簡潔表示
        """
        return (u'ChargingStation(bus=%d, power=%.1fkW, '
                u'connected_evs=%d, load=%.1fkW, strategy=%s)' % 
                (self.bus_number, self.available_power, 
                 len(self.connected_evs), self.get_total_load(),
                 self.current_dispatch_strategy))
