# -*- coding: utf-8 -*-
"""
電動車模型 (EV Model)
=====================================
功能: 定義單台電動車的屬性和充電行為
- EV 基本信息管理
- SOC (State of Charge) 追蹤
- 充電狀態管理
- 充電功率控制
"""

import config


class EV(object):
    """
    電動車類
    ============================================
    功能: 表示單台電動車的所有屬性和行為
    
    屬性:
        - id: 電動車編號 (int)
        - arrival_time: 到達時間 (小時)
        - departure_time: 離開時間 (小時)
        - soc: 當前電荷狀態 (SOC), 0-1 之間
        - soc_target: 目標 SOC, 0-1 之間
        - battery_capacity: 電池容量 (kWh)
        - max_charging_power: 最大充電功率 (kW)
        - current_charging_power: 當前充電功率 (kW)
        - status: 充電狀態 ('idle', 'charging', 'full', 'disconnected')
        - energy_charged: 已充電能量 (kWh)
        
    方法:
        - update_soc(): 更新 SOC
        - set_charging_power(): 設置充電功率
        - get_remaining_energy(): 獲取需要充電的能量
        - is_charging(): 判斷是否在充電
    """
    
    def __init__(self, ev_id, arrival_time, departure_time, 
                 initial_soc, soc_target, battery_capacity=None,
                 max_charging_power=None):
        """
        初始化電動車
        
        參數:
            ev_id (int): 電動車編號
            arrival_time (float): 到達時間 (小時)
            departure_time (float): 離開時間 (小時)
            initial_soc (float): 初始 SOC [0, 1]
            soc_target (float): 目標 SOC [0, 1]
            battery_capacity (float): 電池容量 (kWh), 默認使用 config
            max_charging_power (float): 最大充電功率 (kW), 默認使用 config
        """
        # 基本信息
        self.id = ev_id
        self.arrival_time = arrival_time
        self.departure_time = departure_time
        
        # 電池信息
        self.battery_capacity = battery_capacity or config.EV_BATTERY_CAPACITY
        self.soc = initial_soc  # 當前 SOC
        self.soc_target = soc_target  # 目標 SOC
        
        # 充電功率信息
        self.max_charging_power = max_charging_power or config.EV_MAX_CHARGING_POWER
        self.current_charging_power = 0.0
        self.min_charging_power = config.EV_MIN_CHARGING_POWER
        
        # 狀態信息
        self.status = 'idle'  # 'idle', 'charging', 'full', 'disconnected'
        self.energy_charged = 0.0  # 已充電的總能量 (kWh)
        
        # 驗證參數合理性
        assert 0 <= initial_soc <= 1, u"初始 SOC 必須在 [0, 1] 之間"
        assert 0 <= soc_target <= 1, u"目標 SOC 必須在 [0, 1] 之間"
        assert initial_soc <= soc_target, u"初始 SOC 不能大於目標 SOC"
        assert arrival_time < departure_time, u"到達時間必須早於離開時間"
    
    def update_soc(self, time_step=config.TIME_STEP):
        """
        根據充電功率更新 SOC
        
        公式:
            ΔEnergy = current_charging_power × time_step × charging_efficiency
            ΔSOC = ΔEnergy / battery_capacity
            new_soc = min(soc + ΔSOC, soc_target)
        
        參數:
            time_step (float): 時間步長 (小時)
        
        返回:
            float: 更新後的 SOC
        """
        if self.status == 'disconnected':
            # 未連接時，SOC 不變
            return self.soc
        
        if self.status == 'full':
            # 已滿電，不再充電
            return self.soc
        
        # 計算充電能量 (考慮充電效率)
        energy_charged_this_step = self.current_charging_power * time_step * config.CHARGING_EFFICIENCY
        
        # 計算 SOC 變化
        soc_increase = energy_charged_this_step / self.battery_capacity
        
        # 更新 SOC (不能超過目標 SOC)
        old_soc = self.soc
        self.soc = min(self.soc + soc_increase, self.soc_target)
        
        # 累計已充電能量
        self.energy_charged += energy_charged_this_step
        
        # 判斷是否達到目標 SOC
        if self.soc >= self.soc_target - 1e-6:
            self.status = 'full'
        
        return self.soc
    
    def set_charging_power(self, power):
        """
        設置充電功率
        
        注意:
            - 功率受最大充電功率限制
            - 功率受當前 SOC 與目標 SOC 距離限制
            - 若已滿電，功率設為 0
        
        參數:
            power (float): 希望設置的充電功率 (kW)
        
        返回:
            float: 實際設置的充電功率 (kW)
        """
        # 若已滿電或未連接，功率設為 0
        if self.status == 'full' or self.status == 'disconnected':
            self.current_charging_power = 0.0
            return self.current_charging_power
        
        # 限制功率不超過最大值
        power = min(power, self.max_charging_power)
        
        # 限制功率非負
        power = max(power, self.min_charging_power)
        
        # 根據充電需求調整功率
        # 若充電到目標 SOC 所需能量較小，限制功率
        remaining_energy_needed = (self.soc_target - self.soc) * self.battery_capacity
        
        # 假設每小時可充電 max_charging_power kWh
        if remaining_energy_needed <= power * config.TIME_STEP * config.CHARGING_EFFICIENCY:
            # 調低功率，使充電恰好達到目標 SOC
            if config.TIME_STEP > 0:
                power = max(remaining_energy_needed / (config.TIME_STEP * config.CHARGING_EFFICIENCY), 0)
        
        self.current_charging_power = power
        self.status = 'charging' if power > 0 else 'idle'
        
        return self.current_charging_power
    
    def get_remaining_energy(self):
        """
        獲取還需充電的能量
        
        公式:
            remaining_energy = (soc_target - soc) × battery_capacity
        
        返回:
            float: 還需充電的能量 (kWh)
        """
        return max(0, (self.soc_target - self.soc) * self.battery_capacity)
    
    def is_charging(self):
        """
        判斷電動車當前是否在充電
        
        返回:
            bool: 是否在充電
        """
        return self.status == 'charging' and self.current_charging_power > 0
    
    def is_connected(self, current_time):
        """
        判斷電動車在某時刻是否已連接
        
        參數:
            current_time (float): 當前時間 (小時)
        
        返回:
            bool: 是否已連接
        """
        if current_time < self.arrival_time or current_time > self.departure_time:
            self.status = 'disconnected'
            self.current_charging_power = 0.0
            return False
        else:
            if self.status == 'disconnected':
                self.status = 'idle'
            return True
    
    def get_info(self):
        """
        獲取 EV 的所有信息 (用於日誌輸出)
        
        返回:
            dict: 包含 EV 所有信息的字典
        """
        info = {
            'ev_id': self.id,
            'arrival_time': self.arrival_time,
            'departure_time': self.departure_time,
            'soc': round(self.soc, 4),
            'soc_target': self.soc_target,
            'battery_capacity': self.battery_capacity,
            'max_charging_power': self.max_charging_power,
            'current_charging_power': round(self.current_charging_power, 4),
            'status': self.status,
            'energy_charged': round(self.energy_charged, 4),
            'remaining_energy': round(self.get_remaining_energy(), 4)
        }
        return info
    
    def __repr__(self):
        """
        電動車字符串表示
        
        返回:
            str: 電動車信息的簡潔表示
        """
        return (u'EV(id=%d, arrival=%.1f, departure=%.1f, '
                u'soc=%.2f, target_soc=%.2f, power=%.1fkW, status=%s)' % 
                (self.id, self.arrival_time, self.departure_time,
                 self.soc, self.soc_target, self.current_charging_power, self.status))
