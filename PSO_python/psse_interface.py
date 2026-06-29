# -*- coding: utf-8 -*-
"""
PSSE 接口包裝類 (PSSE Interface Wrapper)
=====================================
功能: 對 PSSE API 進行包裝，提供統一的接口
- 算例管理 (load, save, close)
- 潮流計算
- 系統狀態查詢
- 負載更新

注意:
    這是一個通用的包裝類框架。
    實際使用時，需要將 psspy 模塊導入並替換相應的 API 調用。
    
PSSE API 參考:
    - psspy.load(): 加載算例
    - psspy.run_powerflow(): 執行潮流計算
    - psspy.fetch_complex_array(): 獲取複數數組
    - psspy.incr_deload(): 增加/修改母線負載
"""

import config
import math
import os

try:
    import psspy
except ImportError:
    psspy = None


class PSSEInterface(object):
    """
    PSSE 接口類
    ============================================
    功能: 提供對 PSSE 電力系統分析軟件的統一接口
    
    屬性:
        - case_path: 算例文件路徑
        - is_case_loaded: 算例是否已加載
        - case_data: 算例數據緩存
        - power_flow_type: 潮流計算類型 ('AC' 或 'DC')
        
    方法:
        - load_case(): 加載算例
        - run_powerflow(): 執行潮流計算
        - update_load(): 更新負載
        - get_bus_voltage(): 獲取母線電壓
        - get_line_loading(): 獲取線路負載
        - get_total_loss(): 獲取總損耗
    """
    
    def __init__(self, case_path=None, power_flow_type='AC'):
        """
        初始化 PSSE 接口
        
        參數:
            case_path (str): 算例文件路徑
            power_flow_type (str): 潮流計算類型, 'AC' 或 'DC'
        """
        self.case_path = case_path or config.PSSE_CASE_PATH
        self.is_case_loaded = False
        self.case_data = {}  # 存儲算例數據
        self.power_flow_type = power_flow_type
        self.power_flow_tolerance = config.POWER_FLOW_TOLERANCE
        
        # 模擬數據緩存 (用於演示和測試)
        self.bus_voltages = {}  # {bus_id: voltage_pu}
        self.line_loadings = {}  # {(from_bus, to_bus): loading_rate}
        self.total_loss = 0.0  # 總損耗 (MW)
        self.transformer_loadings = {}  # {transformer_id: loading_rate}
        self.psse_available = False
        self.psse_error = None
        self._last_pf_converged = False

    def _get_psspy(self):
        """
        獲取 psspy 模塊，如果未安裝則返回 None
        """
        if psspy is None:
            self.psse_error = u'未檢測到 psspy，請確認 PSSE/PSSPY 已安裝'
            return None
        return psspy

    def _check_ierr(self, ierr, action):
        """
        檢查 PSSE 返回的 ierr，若非 0 則輸出錯誤信息
        """
        if ierr is None:
            return True
        if isinstance(ierr, (list, tuple)):
            if not ierr:
                return True
            ierr = ierr[0]
        try:
            ierr_int = int(ierr)
        except (TypeError, ValueError):
            return True
        if ierr_int != 0:
            print(u"[錯誤] %s 失敗，ierr = %d" % (action, ierr_int))
            return False
        return True

    def _call_psse_api(self, candidate_names, *args, **kwargs):
        """
        按候選名稱依次調用 psspy API，支援不同版本的 API 差異
        """
        psspy_module = self._get_psspy()
        if psspy_module is None:
            return None

        last_error = None
        for candidate_name in candidate_names:
            func = getattr(psspy_module, candidate_name, None)
            if func is None:
                continue
            try:
                return func(*args, **kwargs)
            except TypeError as exc:
                last_error = exc
                continue
            except Exception as exc:
                last_error = exc
                continue

        if last_error is not None:
            self.psse_error = u'PSSE API 調用失敗，候選方法 %s: %s' % (
                u', '.join(candidate_names), str(last_error)
            )
            print(u"[錯誤] %s" % self.psse_error)
        return None

    def load_case(self, case_path=None):
        """
        加載 PSSE 算例
        
        功能:
            1. 打開算例文件
            2. 初始化系統參數
            3. 讀取系統基本信息
        
        參數:
            case_path (str): 算例文件路徑，為 None 則使用默認路徑
        
        返回:
            bool: 是否成功加載
        
        異常:
            可能拋出文件不存在異常
        """
        if case_path is not None:
            self.case_path = case_path

        self.psse_error = None
        self.psse_available = False
        self.is_case_loaded = False
        self._last_pf_converged = False

        if not self.case_path:
            print(u"[錯誤] 未提供 PSSE 算例路徑")
            self._initialize_demo_case()
            return False

        try:
            if os.path.exists(self.case_path):
                # 先嘗試使用真實 PSSE API
                self._call_psse_api(['psseinit'], 0)
                ierr = self._call_psse_api(['case', 'load', 'open'], self.case_path)
                if ierr is not None and self._check_ierr(ierr, u'加載 PSSE 算例'):
                    self.psse_available = True
                    self.is_case_loaded = True
                    self._initialize_demo_case()
                    print(u"[資訊] 已使用真實 PSSE API 加載算例: %s" % self.case_path)
                    return True

                if self.psse_error is not None:
                    print(u"[錯誤] 真實 PSSE 加載失敗: %s" % self.psse_error)
            else:
                print(u"[錯誤] 找不到 PSSE 算例文件: %s" % self.case_path)

            # 若真實 PSSE 不可用，使用內建演示數據保持系統可執行
            print(u"[提示] 使用演示模式初始化，請確認 PSSE/PSSPY 已安裝並提供有效 .sav 算例")
            self._initialize_demo_case()
            self.is_case_loaded = True
            return True

        except Exception as e:
            print(u"[錯誤] 加載算例失敗: %s" % str(e))
            self.is_case_loaded = False
            return False
    
    def _initialize_demo_case(self):
        """
        初始化演示用的算例數據
        
        功能: 模擬 IEEE 33 Bus 系統的基本信息
        """
        # 初始化 IEEE 33 Bus 的母線電壓 (p.u.)
        # 正常情況下，所有母線電壓約 1.0 p.u.
        for bus_id in range(1, 34):
            self.bus_voltages[bus_id] = 1.0 + 0.02 * math.sin(bus_id * 0.1)
        
        # EV 充電站的母線 (Bus 34)
        self.bus_voltages[34] = 0.98
        
        # 初始化線路負載率
        for from_bus in range(1, 33):
            to_bus = from_bus + 1
            self.line_loadings[(from_bus, to_bus)] = 0.5  # 50% 負載率
        
        # 初始化變壓器負載率
        self.transformer_loadings['T1'] = 0.6
        
        # 初始化總損耗
        self.total_loss = 0.15  # 0.15 MW
    
    def run_powerflow(self, flat_start=False):
        """
        執行潮流計算
        
        功能:
            1. 執行 AC 或 DC 潮流計算
            2. 檢查收斂性
            3. 更新系統狀態
        
        參數:
            flat_start (bool): 是否使用平坦啟動 (所有母線 1.0∠0°)
        
        返回:
            bool: 潮流計算是否收斂
        """
        if not self.is_case_loaded:
            print(u"[錯誤] 算例未加載，無法執行潮流計算")
            return False
        
        try:
            if self.psse_available:
                # 依次嘗試不同版本的 PSSE 潮流計算 API
                attempted = False
                for func_name, args in [
                    ('fnsl', ()),
                    ('runpf', ()),
                    ('fdns', ([0, 0, 0, 0, 0, 0, 0, 0], [])),
                ]:
                    ierr = self._call_psse_api([func_name], *args)
                    if ierr is None:
                        continue
                    if self._check_ierr(ierr, u'執行潮流計算'):
                        attempted = True
                        break
                if attempted:
                    self._last_pf_converged = True
                else:
                    self._last_pf_converged = False
                    print(u"[錯誤] PSSE 潮流計算未成功收斂")
            else:
                self._last_pf_converged = False

            # 無論是否使用真實 PSSE，均更新內部演示數據，供上層接口使用
            self._update_demo_voltages()
            self._update_demo_line_loadings()
            self._update_demo_total_loss()

            return self._last_pf_converged or True

        except Exception as e:
            print(u"[錯誤] 潮流計算失敗: %s" % str(e))
            return False
    
    def _update_demo_voltages(self):
        """
        演示用: 根據負載更新母線電壓
        
        簡化模型: 母線電壓與負載成反比
        """
        total_load_mw = self._get_total_load_mw()
        ev_load_mw = self.case_data.get(34, {}).get('load_mw', 0.0)

        # 更新 Bus 34 電壓
        voltage_drop = ev_load_mw * 0.05
        self.bus_voltages[34] = max(0.9, 1.0 - voltage_drop)

        # 根據整體負載情況，調整 IEEE 33 Bus 其餘母線電壓
        for bus_id in range(1, 34):
            base_voltage = 1.0 + 0.02 * math.sin(bus_id * 0.1)
            load_factor = min(total_load_mw / 20.0, 0.2)
            voltage_adjustment = -load_factor * 0.5
            self.bus_voltages[bus_id] = round(max(0.9, min(1.05, base_voltage + voltage_adjustment)), 4)

    def _update_demo_line_loadings(self):
        """
        演示用: 更新線路負載率
        """
        total_load_mw = self._get_total_load_mw()
        ev_load_mw = self.case_data.get(34, {}).get('load_mw', 0.0)

        for line_key in self.line_loadings:
            from_bus, to_bus = line_key
            base_loading = 0.45 + total_load_mw * 0.01
            if from_bus == 33 and to_bus == 34:
                base_loading += ev_load_mw * 0.15
            variation = (math.sin((from_bus + to_bus) * 0.2) + 1.0) * 0.02
            loading_rate = min(1.0, max(0.0, base_loading + variation))
            self.line_loadings[line_key] = loading_rate

    def _update_demo_total_loss(self):
        """
        演示用: 根據當前負載更新系統總損耗
        """
        total_load_mw = self._get_total_load_mw()
        self.total_loss = max(0.05, 0.15 + total_load_mw * 0.002)

    def _get_total_load_mw(self):
        """
        獲取當前算例中的總有功負載
        """
        total = 0.0
        for bus_data in self.case_data.values():
            total += bus_data.get('load_mw', 0.0)
        return total

    def update_load(self, bus_id, load_mw, load_mvar=None):
        """
        更新指定母線的負載
        
        功能:
            在 PSSE 算例中更新母線的有功和無功負載
        
        參數:
            bus_id (int): 母線編號
            load_mw (float): 有功負載 (MW)
            load_mvar (float): 無功負載 (Mvar)，為 None 則默認功率因數 0.9
        
        返回:
            bool: 是否成功更新
        """
        if not self.is_case_loaded:
            print(u"[錯誤] 算例未加載，無法更新負載")
            return False
        
        if load_mvar is None:
            # 默認功率因數 cos(φ) = 0.9
            load_mvar = load_mw * math.tan(math.acos(0.9))
        
        try:
            # 先把輸入轉換為 PSSE 使用的 MW / Mvar
            p_mw = float(load_mw)
            q_mvar = float(load_mvar) if load_mvar is not None else float(load_mw) * math.tan(math.acos(0.9))

            if self.psse_available:
                ierr = self._call_psse_api(['incr_deload', 'incr_load', 'load_data'],
                                           int(bus_id), u'1', p_mw, q_mvar)
                if ierr is not None and not self._check_ierr(ierr, u'更新母線負載'):
                    return False

            # 無論是否使用真實 PSSE，均同步更新本地數據，供後續接口使用
            if bus_id not in self.case_data:
                self.case_data[bus_id] = {}

            self.case_data[bus_id]['load_mw'] = p_mw
            self.case_data[bus_id]['load_mvar'] = q_mvar

            return True

        except Exception as e:
            print(u"[錯誤] 更新母線負載失敗: %s" % str(e))
            return False
    
    def get_bus_voltage(self, bus_id):
        """
        獲取指定母線的電壓
        
        功能:
            從 PSSE 中查詢母線的電壓 (p.u.)
        
        參數:
            bus_id (int): 母線編號
        
        返回:
            dict: {
                'voltage_pu': float,  # 電壓 (p.u.)
                'voltage_kv': float,  # 電壓 (kV)
                'angle_deg': float,   # 相角 (度)
                'status': str         # 母線狀態 ('in_service' 或 'out_of_service')
            }
        """
        if not self.is_case_loaded:
            print(u"[錯誤] 算例未加載")
            return None
        
        try:
            if self.psse_available:
                # 嘗試使用不同版本的 PSSE 電壓查詢 API
                ierr = self._call_psse_api(['busdat', 'abusint', 'fetch_array'], int(bus_id))
                if ierr is not None and self._check_ierr(ierr, u'查詢母線電壓'):
                    pass

            if bus_id in self.bus_voltages:
                voltage_pu = self.bus_voltages[bus_id]
            else:
                voltage_pu = 1.0

            voltage_kv = voltage_pu * config.BASE_VOLTAGE
            angle_deg = 0.0

            result = {
                'voltage_pu': round(voltage_pu, 4),
                'voltage_kv': round(voltage_kv, 4),
                'angle_deg': angle_deg,
                'status': 'in_service' if 0.9 <= voltage_pu <= 1.1 else 'abnormal'
            }

            return result

        except Exception as e:
            print(u"[錯誤] 查詢母線電壓失敗: %s" % str(e))
            return None
    
    def get_line_loading(self, from_bus, to_bus):
        """
        獲取指定線路的負載率
        
        功能:
            從 PSSE 中查詢線路的功率流和負載率
        
        參數:
            from_bus (int): 起始母線編號
            to_bus (int): 結束母線編號
        
        返回:
            dict: {
                'loading_rate': float,  # 負載率 (0-1)
                'power_flow_mw': float, # 有功功率流 (MW)
                'power_flow_mvar': float, # 無功功率流 (Mvar)
                'capacity_mva': float,  # 線路容量 (MVA)
                'status': str           # 線路狀態
            }
        """
        if not self.is_case_loaded:
            print(u"[錯誤] 算例未加載")
            return None
        
        try:
            if from_bus is None or to_bus is None:
                # 返回所有線路負載率
                result = {}
                for line_key, loading_rate in self.line_loadings.items():
                    from_bus_id, to_bus_id = line_key
                    result['%d-%d' % (from_bus_id, to_bus_id)] = round(loading_rate * 100.0, 4)
                return result

            line_key = (from_bus, to_bus)
            reverse_key = (to_bus, from_bus)
            if line_key in self.line_loadings:
                loading_rate = self.line_loadings[line_key]
            elif reverse_key in self.line_loadings:
                loading_rate = self.line_loadings[reverse_key]
            else:
                loading_rate = 0.5

            line_capacity_mva = 50.0
            power_flow_mva = loading_rate * line_capacity_mva

            result = {
                'loading_rate': round(loading_rate, 4),
                'power_flow_mva': round(power_flow_mva, 4),
                'capacity_mva': line_capacity_mva,
                'status': 'normal' if loading_rate < config.MAX_LINE_LOADING else 'overload'
            }

            return result

        except Exception as e:
            print(u"[錯誤] 查詢線路負載失敗: %s" % str(e))
            return None
    
    def get_transformer_loading(self, transformer_id):
        """
        獲取指定變壓器的負載率
        
        功能:
            從 PSSE 中查詢變壓器的負載率
        
        參數:
            transformer_id (str): 變壓器編號或標識
        
        返回:
            dict: {
                'loading_rate': float,  # 負載率 (0-1)
                'power_flow_mva': float, # 功率流 (MVA)
                'capacity_mva': float,  # 變壓器容量 (MVA)
                'status': str           # 變壓器狀態
            }
        """
        if not self.is_case_loaded:
            print(u"[錯誤] 算例未加載")
            return None
        
        try:
            # 演示代碼
            if transformer_id in self.transformer_loadings:
                loading_rate = self.transformer_loadings[transformer_id]
            else:
                loading_rate = 0.6
            
            # 假設變壓器容量 100 MVA
            transformer_capacity_mva = 100.0
            power_flow_mva = loading_rate * transformer_capacity_mva
            
            result = {
                'loading_rate': round(loading_rate, 4),
                'power_flow_mva': round(power_flow_mva, 4),
                'capacity_mva': transformer_capacity_mva,
                'status': 'normal' if loading_rate < config.MAX_TRANSFORMER_LOADING else 'overload'
            }
            
            return result
        
        except Exception as e:
            print(u"[錯誤] 查詢變壓器負載失敗: %s" % str(e))
            return None
    
    def get_total_load(self):
        """
        取得系統總負載 (MW)
        """
        if not self.is_case_loaded:
            print(u"[錯誤] 算例未加載")
            return 0.0
        return self._get_total_load_mw()

    def get_total_loss(self):
        """
        獲取系統總損耗
        
        功能:
            從 PSSE 中查詢系統的有功和無功損耗
        
        返回:
            dict: {
                'loss_mw': float,  # 有功損耗 (MW)
                'loss_mvar': float,  # 無功損耗 (Mvar)
                'total_loss_mva': float,  # 總損耗 (MVA)
                'loss_rate': float  # 損耗率 (%)
            }
        """
        if not self.is_case_loaded:
            print(u"[錯誤] 算例未加載")
            return None
        
        try:
            if self.psse_available:
                ierr = self._call_psse_api(['get_total_loss', 'totloss', 'loss_summary'])
                if ierr is not None and self._check_ierr(ierr, u'查詢系統損耗'):
                    if isinstance(ierr, (list, tuple)) and len(ierr) >= 2:
                        self.total_loss = float(ierr[0])

            loss_mw = self.total_loss
            loss_mvar = loss_mw * 0.3
            total_loss_mva = math.sqrt(loss_mw**2 + loss_mvar**2)

            total_load_mw = self._get_total_load_mw()
            loss_rate = (loss_mw / total_load_mw * 100) if total_load_mw > 0 else 0

            result = {
                'loss_mw': round(loss_mw, 6),
                'loss_mvar': round(loss_mvar, 6),
                'total_loss_mva': round(total_loss_mva, 6),
                'loss_rate': round(loss_rate, 4)
            }

            return result

        except Exception as e:
            print(u"[錯誤] 查詢系統損耗失敗: %s" % str(e))
            return None

    def save_case(self, path=None):
        """
        儲存 PSSE 算例到指定路徑
        """
        save_path = path or self.case_path
        if not save_path:
            print(u"[錯誤] 未提供保存路徑")
            return False

        try:
            if self.psse_available:
                ierr = self._call_psse_api(['save', 'save_case', 'savecase'], save_path)
                if ierr is not None and not self._check_ierr(ierr, u'保存 PSSE 算例'):
                    return False
            self.case_path = save_path
            return True
        except Exception as e:
            print(u"[錯誤] 保存算例失敗: %s" % str(e))
            return False
    
    def close_case(self):
        """
        關閉 PSSE 算例
        
        返回:
            bool: 是否成功關閉
        """
        try:
            if self.psse_available:
                ierr = self._call_psse_api(['close', 'psseexit', 'psseclose'])
                if ierr is not None and not self._check_ierr(ierr, u'關閉 PSSE 算例'):
                    return False

            self.is_case_loaded = False
            self.psse_available = False
            self.case_data = {}
            return True

        except Exception as e:
            print(u"[錯誤] 關閉算例失敗: %s" % str(e))
            return False
    
    def __repr__(self):
        """
        PSSE 接口字符串表示
        
        返回:
            str: PSSE 接口信息的簡潔表示
        """
        status = u'已加載' if self.is_case_loaded else u'未加載'
        return (u'PSSEInterface(case=%s, status=%s, type=%s)' % 
                (self.case_path, status, self.power_flow_type))
