# -*- coding: utf-8 -*-
"""
日誌記錄模組 (Logger Module)
=====================================
功能: 管理模擬結果的記錄和輸出
- 實時日誌記錄
- CSV 輸出
- 結果統計
"""

import config
import csv
import os
import sys
from datetime import datetime


class Logger(object):
    """
    日誌記錄器類
    ============================================
    功能: 記錄模擬過程中的所有數據
    
    記錄內容:
        - 時間點
        - 母線電壓
        - EV 負載
        - 總負載
        - 充電功率
        - SOC
        - 系統損耗
        - 充電成本
        - 線路負載
        - 變壓器負載
    """
    
    def __init__(self, output_dir=None, filename=None, level='INFO'):
        """
        初始化日誌記錄器
        
        參數:
            output_dir (str): 輸出目錄，為 None 則使用 config 中的默認值
            filename (str): 輸出文件名，為 None 則使用 config 中的默認值
            level (str): 日誌級別 ('DEBUG', 'INFO', 'WARNING', 'ERROR')
        """
        self.output_dir = output_dir or config.OUTPUT_DIR
        self.filename = filename or config.OUTPUT_FILENAME
        self.level = level
        
        # 創建輸出目錄如果不存在
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
        
        self.filepath = os.path.join(self.output_dir, self.filename)
        
        # 記錄數據
        self.data = []
        self.log_history = []
        
        # 日誌級別映射
        self.level_map = {'DEBUG': 0, 'INFO': 1, 'WARNING': 2, 'ERROR': 3}
        self.current_level = self.level_map.get(level, 1)
    
    def log(self, message, level='INFO'):
        """
        輸出日誌信息
        
        參數:
            message (str): 日誌信息
            level (str): 信息級別
        """
        msg_level = self.level_map.get(level, 1)
        if msg_level >= self.current_level:
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            output = u'[%s] [%s] %s' % (timestamp, level, message)
            print(output)
            self.log_history.append({
                'time': timestamp,
                'level': level,
                'message': message
            })
    
    def record_timestep(self, time, charging_station, psse_interface, event_manager=None):
        """
        記錄某個時間步的完整數據
        
        參數:
            time (float): 當前時間 (小時)
            charging_station (ChargingStation): 充電站對象
            psse_interface (PSSEInterface): PSSE 接口對象
            event_manager (EventManager): 事件管理器
        """
        # 收集所有需要的數據
        record = {
            'time': time,
        }
        
        # EV 充電站數據
        if charging_station:
            record['ev_station_bus'] = charging_station.bus_number
            record['available_power'] = charging_station.available_power
            record['total_ev_load'] = charging_station.get_total_load()
            record['connected_ev_count'] = len(charging_station.connected_evs)
            record['active_ev_count'] = len(charging_station.get_active_evs(time))
            record['total_energy_demand'] = charging_station.get_total_energy_demand()
            
            # EV 平均 SOC
            if charging_station.connected_evs:
                avg_soc = sum(ev.soc for ev in charging_station.connected_evs) / \
                         len(charging_station.connected_evs)
                record['avg_ev_soc'] = round(avg_soc, 4)
            else:
                record['avg_ev_soc'] = 0.0
        
        # PSSE 系統數據
        if psse_interface:
            # 查詢 EV 充電站所在母線的電壓
            if psse_interface.is_case_loaded:
                bus_voltage = psse_interface.get_bus_voltage(config.BUS_EV)
                if bus_voltage:
                    record['bus_voltage_pu'] = bus_voltage['voltage_pu']
                    record['bus_voltage_kv'] = bus_voltage['voltage_kv']
                    record['bus_voltage_status'] = bus_voltage['status']
                
                # 查詢線路負載
                line_loading = psse_interface.get_line_loading(33, 34)
                if line_loading:
                    record['line_loading_rate'] = line_loading['loading_rate']
                    record['line_loading_status'] = line_loading['status']
                
                # 查詢變壓器負載
                transformer_loading = psse_interface.get_transformer_loading('T1')
                if transformer_loading:
                    record['transformer_loading_rate'] = transformer_loading['loading_rate']
                    record['transformer_loading_status'] = transformer_loading['status']
                
                # 查詢系統損耗
                total_loss = psse_interface.get_total_loss()
                if total_loss:
                    record['total_loss_mw'] = total_loss['loss_mw']
                    record['loss_rate'] = total_loss['loss_rate']
        
        # 事件信息
        if event_manager:
            active_events = event_manager.get_active_events()
            record['active_event_count'] = len(active_events)
            record['active_event_type'] = ','.join(e.event_type for e in active_events) if active_events else ''
            record['active_event_ids'] = ','.join(str(e.event_id) for e in active_events)
            recovered_events = getattr(event_manager, 'get_recovered_events', lambda: [])()
            record['recovered_event_ids'] = ','.join(str(e.event_id) for e in recovered_events)

        # 成本計算 (簡化模型)
        record['charging_cost'] = record.get('total_ev_load', 0) * config.ELECTRICITY_PRICE * config.TIME_STEP

        # 累計充電能量
        if charging_station and charging_station.connected_evs:
            total_energy_charged = sum(ev.energy_charged for ev in charging_station.connected_evs)
        else:
            total_energy_charged = 0.0
        record['total_energy_charged'] = round(total_energy_charged, 4)

        self.data.append(record)
    
    def save_to_csv(self):
        """
        將記錄保存為 CSV 文件
        
        返回:
            bool: 是否成功保存
        """
        if not self.data:
            print(u"[警告] 沒有數據可保存")
            return False
        
        try:
            # 獲取所有欄位名稱
            fieldnames = sorted(set(
                key for record in self.data for key in record.keys()
            ))
            
            # 按時間排序
            self.data.sort(key=lambda x: x.get('time', 0))
            
            # 寫入 CSV 文件
            if sys.version_info[0] >= 3:
                with open(self.filepath, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(self.data)
            else:
                with open(self.filepath, 'wb') as csvfile:
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(self.data)
            
            self.log(u'結果已保存到: %s' % self.filepath, 'INFO')
            return True
        
        except Exception as e:
            self.log(u'保存 CSV 失敗: %s' % str(e), 'ERROR')
            return False
    
    def get_statistics(self):
        """
        計算模擬結果的統計信息
        
        返回:
            dict: 包含各項統計信息的字典
        """
        if not self.data:
            return {}
        
        stats = {
            'simulation_time': len(self.data),
            'avg_ev_load': 0.0,
            'max_ev_load': 0.0,
            'avg_soc': 0.0,
            'total_cost': 0.0,
            'avg_voltage': 0.0,
            'min_voltage': 1.0,
            'max_voltage': 0.0,
            'avg_line_loading': 0.0,
            'max_line_loading': 0.0,
            'total_energy_charged': 0.0,
            'avg_system_loss': 0.0,
            'loss_samples': 0,
            'avg_energy_charged': 0.0,
            'voltage_violations': 0
        }
        
        loads = []
        socs = []
        voltages = []
        line_loadings = []
        
        for record in self.data:
            # EV 負載統計
            if 'total_ev_load' in record:
                loads.append(record['total_ev_load'])
            
            # SOC 統計
            if 'avg_ev_soc' in record:
                socs.append(record['avg_ev_soc'])
            
            # 電壓統計
            if 'bus_voltage_pu' in record:
                voltage = record['bus_voltage_pu']
                voltages.append(voltage)
                if voltage < config.MIN_BUS_VOLTAGE or voltage > config.MAX_BUS_VOLTAGE:
                    stats['voltage_violations'] += 1
            
            # 線路負載統計
            if 'line_loading_rate' in record:
                line_loadings.append(record['line_loading_rate'])
            
            # 成本統計
            if 'charging_cost' in record:
                stats['total_cost'] += record['charging_cost']
            
            # 系統損耗統計
            if 'total_loss_mw' in record:
                stats['avg_system_loss'] += record['total_loss_mw']
                stats['loss_samples'] += 1
            
            if 'total_energy_charged' in record:
                stats['total_energy_charged'] += record['total_energy_charged']
        
        # 計算平均值
        if loads:
            stats['avg_ev_load'] = sum(loads) / len(loads)
            stats['max_ev_load'] = max(loads)
        
        if socs:
            stats['avg_soc'] = sum(socs) / len(socs)
        
        if voltages:
            stats['avg_voltage'] = sum(voltages) / len(voltages)
            stats['min_voltage'] = min(voltages)
            stats['max_voltage'] = max(voltages)
        
        if line_loadings:
            stats['avg_line_loading'] = sum(line_loadings) / len(line_loadings)
            stats['max_line_loading'] = max(line_loadings)
        
        if stats['loss_samples'] > 0:
            stats['avg_system_loss'] = stats['avg_system_loss'] / stats['loss_samples']
        else:
            stats['avg_system_loss'] = 0.0
        
        if stats['simulation_time'] > 0:
            stats['avg_energy_charged'] = stats['total_energy_charged'] / stats['simulation_time']
        else:
            stats['avg_energy_charged'] = 0.0
        
        return stats
    
    def print_summary(self):
        """
        輸出模擬結果摘要
        """
        stats = self.get_statistics()
        
        print(u'\n' + u'='*60)
        print(u'模擬結果摘要')
        print(u'='*60)
        print(u'模擬時長: %.0f 小時' % stats.get('simulation_time', 0))
        print(u'平均 EV 負載: %.2f kW' % stats.get('avg_ev_load', 0))
        print(u'最大 EV 負載: %.2f kW' % stats.get('max_ev_load', 0))
        print(u'平均 SOC: %.2f%%' % (stats.get('avg_soc', 0) * 100))
        print(u'總充電成本: ¥ %.2f' % stats.get('total_cost', 0))
        print(u'平均母線電壓: %.4f p.u.' % stats.get('avg_voltage', 0))
        print(u'最小母線電壓: %.4f p.u.' % stats.get('min_voltage', 0))
        print(u'最大母線電壓: %.4f p.u.' % stats.get('max_voltage', 0))
        print(u'電壓越限次數: %d 次' % stats.get('voltage_violations', 0))
        print(u'平均線路負載率: %.2f%%' % (stats.get('avg_line_loading', 0) * 100))
        print(u'最大線路負載率: %.2f%%' % (stats.get('max_line_loading', 0) * 100))
        print(u'平均系統損耗: %.4f MW' % stats.get('avg_system_loss', 0))
        print(u'總充電能量: %.4f kWh' % stats.get('total_energy_charged', 0))
        print(u'平均每時充電能量: %.4f kWh' % stats.get('avg_energy_charged', 0))
        print(u'='*60 + u'\n')
    
    def __repr__(self):
        """
        日誌記錄器字符串表示
        
        返回:
            str: 日誌記錄器信息的簡潔表示
        """
        return (u'Logger(output=%s, records=%d, level=%s)' % 
                (self.filepath, len(self.data), self.level))
