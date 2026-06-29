# -*- coding: utf-8 -*-
"""
事件模組 (Event Module)
=====================================
功能: 定義和管理系統事件
- 事件定義
- 事件觸發條件
- 事件日誌
"""

import config


class Event(object):
    """
    事件基類
    ============================================
    功能: 表示系統中發生的事件
    
    屬性:
        - event_id: 事件編號 (int)
        - event_type: 事件類型 (str)
        - trigger_time: 觸發時間 (小時)
        - event_duration: 事件持續時間 (小時)
        - parameters: 事件參數字典
        - is_triggered: 事件是否已觸發
    """
    
    def __init__(self, event_id, event_type, trigger_time, 
                 duration=None, **parameters):
        """
        初始化事件
        
        參數:
            event_id (int): 事件編號
            event_type (str): 事件類型
                - 'load_reduction': 功率降載
                - 'load_increase': 功率增加
                - 'bus_outage': 母線失電
                - 'line_outage': 線路故障
            trigger_time (float): 事件觸發時間 (小時)
            duration (float): 事件持續時間 (小時)，默認為持續到模擬結束
            **parameters: 其他事件參數
        """
        self.event_id = event_id
        self.event_type = event_type
        self.trigger_time = trigger_time
        self.event_duration = duration
        self.parameters = parameters
        self.is_triggered = False
        self.is_recovered = False
        self.trigger_time_actual = None
        self.recovery_time = None
    
    def check_trigger(self, current_time):
        """
        檢查事件是否應被觸發
        
        參數:
            current_time (float): 當前時間 (小時)
        
        返回:
            bool: 是否應觸發事件
        """
        if not self.is_triggered and current_time >= self.trigger_time:
            self.is_triggered = True
            self.is_recovered = False
            self.trigger_time_actual = current_time
            return True
        return False
    
    def check_recovery(self, current_time):
        """
        檢查事件是否應結束/恢復
        
        參數:
            current_time (float): 當前時間 (小時)
        
        返回:
            bool: 是否應結束事件
        """
        if self.is_triggered and not self.is_recovered and self.event_duration is not None:
            if current_time >= self.trigger_time + self.event_duration:
                self.recovery_time = current_time
                self.is_recovered = True
                return True
        return False
    
    def is_active(self, current_time):
        """
        判斷事件在某時刻是否活躍 (已觸發且未結束)
        
        參數:
            current_time (float): 當前時間 (小時)
        
        返回:
            bool: 事件是否活躍
        """
        if not self.is_triggered or self.is_recovered:
            return False
        
        if self.event_duration is None:
            return True
        
        return current_time < self.trigger_time + self.event_duration

    def reset(self):
        """
        重置事件狀態，允許重新使用事件對象
        """
        self.is_triggered = False
        self.is_recovered = False
        self.trigger_time_actual = None
        self.recovery_time = None
    
    def get_info(self):
        """
        獲取事件信息
        
        返回:
            dict: 事件信息字典
        """
        info = {
            'event_id': self.event_id,
            'event_type': self.event_type,
            'trigger_time': self.trigger_time,
            'duration': self.event_duration,
            'is_triggered': self.is_triggered,
            'parameters': self.parameters
        }
        return info
    
    def __repr__(self):
        """
        事件字符串表示
        
        返回:
            str: 事件信息的簡潔表示
        """
        return (u'Event(id=%d, type=%s, trigger_time=%.1f, '
                u'duration=%s, triggered=%s)' % 
                (self.event_id, self.event_type, self.trigger_time,
                 self.event_duration, self.is_triggered))


class LoadReductionEvent(Event):
    """
    降載事件類
    ============================================
    功能: 表示系統功率降載事件
    
    特殊參數:
        - affected_bus: 受影響的母線編號 (int)
        - original_power: 原始功率 (kW)
        - reduced_power: 降載後功率 (kW)
    """
    
    def __init__(self, event_id, trigger_time, 
                 affected_bus, original_power, reduced_power,
                 duration=None):
        """
        初始化降載事件
        
        參數:
            event_id (int): 事件編號
            trigger_time (float): 觸發時間 (小時)
            affected_bus (int): 受影響的母線編號
            original_power (float): 原始功率 (kW)
            reduced_power (float): 降載後功率 (kW)
            duration (float): 事件持續時間 (小時)，為 None 表示持續到模擬結束
        """
        parameters = {
            'affected_bus': affected_bus,
            'original_power': original_power,
            'reduced_power': reduced_power,
            'power_loss': original_power - reduced_power
        }
        
        super(LoadReductionEvent, self).__init__(
            event_id=event_id,
            event_type='load_reduction',
            trigger_time=trigger_time,
            duration=duration,
            **parameters
        )
    
    def __repr__(self):
        """
        降載事件字符串表示
        
        返回:
            str: 事件信息的簡潔表示
        """
        return (u'LoadReductionEvent(id=%d, trigger_time=%.1f, '
                u'bus=%d, power=%.0f->%.0f kW, triggered=%s)' % 
                (self.event_id, self.trigger_time,
                 self.parameters['affected_bus'],
                 self.parameters['original_power'],
                 self.parameters['reduced_power'],
                 self.is_triggered))


class LoadIncreaseEvent(Event):
    """
    提載事件類
    ============================================
    功能: 表示系統功率增加事件

    特殊參數:
        - affected_bus: 受影響的母線編號 (int)
        - original_power: 原始功率 (kW)
        - increased_power: 增載後功率 (kW)
    """

    def __init__(self, event_id, trigger_time,
                 affected_bus, original_power, increased_power,
                 duration=None):
        parameters = {
            'affected_bus': affected_bus,
            'original_power': original_power,
            'increased_power': increased_power,
            'power_gain': increased_power - original_power
        }
        super(LoadIncreaseEvent, self).__init__(
            event_id=event_id,
            event_type='load_increase',
            trigger_time=trigger_time,
            duration=duration,
            **parameters
        )

    def __repr__(self):
        return (u'LoadIncreaseEvent(id=%d, trigger_time=%.1f, '
                u'bus=%d, power=%.0f->%.0f kW, triggered=%s)' %
                (self.event_id, self.trigger_time,
                 self.parameters['affected_bus'],
                 self.parameters['original_power'],
                 self.parameters['increased_power'],
                 self.is_triggered))


class BusOutageEvent(Event):
    """
    母線故障事件類
    ============================================
    功能: 表示單個母線失電事件

    特殊參數:
        - affected_bus: 失電母線編號 (int)
    """

    def __init__(self, event_id, trigger_time,
                 affected_bus, duration=None):
        parameters = {
            'affected_bus': affected_bus
        }
        super(BusOutageEvent, self).__init__(
            event_id=event_id,
            event_type='bus_outage',
            trigger_time=trigger_time,
            duration=duration,
            **parameters
        )

    def __repr__(self):
        return (u'BusOutageEvent(id=%d, trigger_time=%.1f, '
                u'bus=%d, duration=%s, triggered=%s)' %
                (self.event_id, self.trigger_time,
                 self.parameters['affected_bus'],
                 self.event_duration,
                 self.is_triggered))


class LineOutageEvent(Event):
    """
    線路故障事件類
    ============================================
    功能: 表示兩端母線之間的線路故障事件

    特殊參數:
        - from_bus: 起始母線編號 (int)
        - to_bus: 終止母線編號 (int)
    """

    def __init__(self, event_id, trigger_time,
                 from_bus, to_bus, duration=None):
        parameters = {
            'from_bus': from_bus,
            'to_bus': to_bus
        }
        super(LineOutageEvent, self).__init__(
            event_id=event_id,
            event_type='line_outage',
            trigger_time=trigger_time,
            duration=duration,
            **parameters
        )

    def __repr__(self):
        return (u'LineOutageEvent(id=%d, trigger_time=%.1f, '
                u'line=%d-%d, duration=%s, triggered=%s)' %
                (self.event_id, self.trigger_time,
                 self.parameters['from_bus'],
                 self.parameters['to_bus'],
                 self.event_duration,
                 self.is_triggered))


class EventManager(object):
    """
    事件管理器
    ============================================
    功能: 管理和跟蹤所有系統事件
    
    屬性:
        - events: 事件列表
        - active_events: 當前活躍的事件列表
    """
    
    def __init__(self):
        """
        初始化事件管理器
        """
        self.events = []
        self.active_events = []
        self.event_history = []
        self.last_recovered_events = []
    
    def add_event(self, event):
        """
        添加事件
        
        參數:
            event (Event): 要添加的事件對象
        
        返回:
            bool: 是否成功添加
        """
        if isinstance(event, Event):
            self.events.append(event)
            return True
        return False
    
    def update(self, current_time):
        """
        更新事件狀態
        
        功能:
            1. 檢查所有事件的觸發條件
            2. 檢查事件的結束條件
            3. 更新活躍事件列表
        
        參數:
            current_time (float): 當前時間 (小時)
        
        返回:
            list: 本時刻新觸發的事件列表
        """
        newly_triggered = []
        
        # 更新活躍事件列表
        self.active_events = []
        
        self.last_recovered_events = []
        for event in self.events:
            # 檢查是否觸發
            if event.check_trigger(current_time):
                newly_triggered.append(event)
                self.event_history.append({
                    'time': current_time,
                    'event': event,
                    'action': 'triggered'
                })
            
            # 檢查是否結束
            if event.check_recovery(current_time):
                self.last_recovered_events.append(event)
                self.event_history.append({
                    'time': current_time,
                    'event': event,
                    'action': 'recovered'
                })
            
            # 更新活躍狀態
            if event.is_active(current_time):
                self.active_events.append(event)
        
        return newly_triggered
    
    def get_active_events(self):
        """
        獲取當前活躍的所有事件
        
        返回:
            list: 活躍事件列表
        """
        return self.active_events
    
    def get_recovered_events(self):
        """
        獲取最近一次更新後恢復的事件
        
        返回:
            list: 最近恢復的事件列表
        """
        return self.last_recovered_events
    
    def get_events_by_type(self, event_type):
        """
        獲取指定類型的所有事件
        
        參數:
            event_type (str): 事件類型
        
        返回:
            list: 指定類型的事件列表
        """
        return [e for e in self.events if e.event_type == event_type]
    
    def get_event_by_id(self, event_id):
        """
        根據事件 ID 獲取事件
        
        參數:
            event_id (int): 事件編號
        
        返回:
            Event or None
        """
        for event in self.events:
            if event.event_id == event_id:
                return event
        return None

    def remove_event(self, event_id):
        """
        根據 ID 刪除事件
        
        參數:
            event_id (int): 事件編號
        
        返回:
            bool: 是否成功刪除
        """
        for idx, event in enumerate(self.events):
            if event.event_id == event_id:
                self.events.pop(idx)
                return True
        return False

    def clear_events(self):
        """
        清除所有事件
        """
        self.events = []
        self.active_events = []
        self.event_history = []
        self.last_recovered_events = []

    def get_info(self):
        """
        獲取事件管理器的信息
        
        返回:
            dict: 事件管理器信息字典
        """
        info = {
            'total_events': len(self.events),
            'active_events_count': len(self.active_events),
            'events': [e.get_info() for e in self.events]
        }
        return info
    
    def __repr__(self):
        """
        事件管理器字符串表示
        
        返回:
            str: 事件管理器信息的簡潔表示
        """
        return (u'EventManager(total_events=%d, active_events=%d)' % 
                (len(self.events), len(self.active_events)))
