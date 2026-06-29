# EV 充電站 PSSE 聯合模擬系統

## 項目概述

本項目實現了一個完整的電動車 (EV) 充電站與 IEEE 33 Bus 配電系統聯合模擬平台。使用 Python 2.7、PSSE API 和最佳化演算法，實現了電動車充電功率的智能分配和控制。

**原始題目**: 專題 - 電動車充電站社區大樓

### 核心功能

- **IEEE 33 Bus 配電系統**: 基於標準 IEEE 33 母線配電系統的電力系統模擬
- **EV 充電站模型**: 完整的電動車充電行為模擬
- **功率分配策略**: 
  - 平均分配 (Equal Sharing) ✓ 已實現
  - 優先級控制 (Priority Control) - 接口預留
  - 粒子群優化 (PSO) - 接口預留
  - 模型預測控制 (MPC) - 接口預留
  - 強化學習 (RL) - 接口預留
- **事件管理**: 支持功率降載、變壓器故障等事件模擬
- **結果輸出**: CSV 格式的詳細模擬結果記錄

## 項目結構

```
PSO_python/
├── config.py                  # 配置參數管理
├── ev.py                      # EV 模型類
├── charging_station.py        # 充電站模型類
├── psse_interface.py          # PSSE 接口包裝類
├── event.py                   # 事件管理類
├── controller.py              # 控制策略類
├── logger.py                  # 日誌記錄類
├── utils.py                   # 工具函數
├── main.py                    # 主程序
├── test_demo.py               # 測試和演示腳本
├── output/                    # 輸出目錄 (CSV 結果)
└── README.md                  # 本文件
```

## 快速開始

### 環境要求

- **Python 2.7** (重要：本項目使用 Python 2.7)
- PSSE (Power System Simulator for Engineering)
- PSSPY API (PSSE Python Interface)

### 安裝步驟

1. 確保 Python 2.7 已安裝
2. 配置 PSSE 環境並安裝 PSSPY
3. 克隆或複製本項目到本地
4. 根據需要修改 `config.py` 中的參數

### 運行模擬

#### 方式 1: 運行完整模擬

```bash
python main.py
```

輸出結果保存到 `./output/simulation_result.csv`

#### 方式 2: 運行測試/演示

```bash
python test_demo.py
```

演示所有模塊的基本功能

#### 方式 3: 在 Python 中調用

```python
from main import main, main_advanced

# 運行標準模擬
success = main()

# 或運行自定義的高級模擬
success = main_advanced()
```

---

## 詳細文檔

### 模塊說明

#### 1. config.py - 配置參數

集中管理所有配置參數。主要參數包括：

```python
# IEEE 33 Bus 參數
BUS_EV = 34                          # EV 充電站所連接母線
BASE_VOLTAGE = 12.66                 # 基礎電壓 (kV)
BASE_POWER = 100.0                   # 基礎功率 (MVA)

# 功率參數
INITIAL_POWER = 300                  # 初始功率 (kW)
REDUCED_POWER = 200                  # 降載後功率 (kW)
EVENT_TIME = 10                      # 事件發生時間 (小時)

# 模擬參數
TIME_STEP = 1                        # 時間步長 (小時)
SIMULATION_HOUR = 24                 # 模擬總時間 (小時)

# EV 參數
EV_BATTERY_CAPACITY = 60.0           # 電池容量 (kWh)
EV_MAX_CHARGING_POWER = 50.0         # 最大充電功率 (kW)
CHARGING_EFFICIENCY = 0.95           # 充電效率

# 控制策略
CONTROL_STRATEGY = 'equal_sharing'   # 當前策略
```

#### 2. ev.py - EV 模型

定義單台電動車的所有屬性和行為。

**EV 屬性**:
- `id`: 電動車編號
- `arrival_time` / `departure_time`: 到達/離開時間
- `soc`: 當前電荷狀態 (0-1)
- `soc_target`: 目標 SOC
- `battery_capacity`: 電池容量 (kWh)
- `current_charging_power`: 當前充電功率 (kW)
- `status`: 充電狀態 ('idle', 'charging', 'full', 'disconnected')

**主要方法**:
```python
ev.update_soc(time_step)           # 更新 SOC
ev.set_charging_power(power)       # 設置充電功率
ev.is_charging()                   # 判斷是否在充電
ev.get_remaining_energy()          # 獲取需充電能量
```

#### 3. charging_station.py - 充電站

管理多台 EV 和功率分配。

**主要方法**:
```python
station.add_ev(ev)                 # 添加 EV
station.dispatch(time, strategy)   # 執行功率分配
station.get_total_load()           # 獲取總負載
station.update(time, time_step)    # 更新充電站狀態
```

#### 4. psse_interface.py - PSSE 接口

對 PSSE API 進行包裝。

**主要方法**:
```python
psse.load_case(case_path)          # 加載算例
psse.run_powerflow()               # 執行潮流計算
psse.update_load(bus_id, load_mw)  # 更新負載
psse.get_bus_voltage(bus_id)       # 查詢母線電壓
psse.get_line_loading(from_bus, to_bus)  # 查詢線路負載
psse.get_total_loss()              # 查詢系統損耗
psse.close_case()                  # 關閉算例
```

#### 5. event.py - 事件管理

定義和管理系統事件。

**支持的事件類型**:
- `load_reduction`: 功率降載
- 其他類型可以擴展

**使用方法**:
```python
event = LoadReductionEvent(
    event_id=1,
    trigger_time=10,
    affected_bus=34,
    original_power=300,
    reduced_power=200,
    duration=None
)

event_manager = EventManager()
event_manager.add_event(event)
newly_triggered = event_manager.update(current_time)
```

#### 6. controller.py - 控制策略

實現功率分配算法。

**可用策略**:
- `equal_sharing`: 平均分配 (已實現) ✓
- `priority`: 優先級分配 (接口預留)
- `pso`: PSO 優化 (接口預留)
- `mpc`: MPC 控制 (接口預留)
- `rl`: 強化學習 (接口預留)

**使用方法**:
```python
controller = create_controller(station, 'equal_sharing')
result = controller.execute(current_time, event_manager)
```

#### 7. logger.py - 日誌記錄

記錄和輸出模擬結果。

**主要方法**:
```python
logger.record_timestep(time, station, psse, event_manager)
logger.save_to_csv()               # 保存為 CSV
logger.print_summary()             # 輸出統計信息
logger.get_statistics()            # 獲取統計數據
```

#### 8. utils.py - 工具函數

提供通用工具函數。

**主要函數**:
```python
evs = generate_ev_fleet(num_evs, seed)      # 生成 EV 隊伍
em = create_event_manager_with_events()     # 創建事件管理器
validate_simulation_parameters()            # 驗證配置參數
print_simulation_config()                   # 打印配置信息
print(format_power(1500))                   # 格式化功率
print(format_soc(0.75))                     # 格式化 SOC
```

#### 9. main.py - 主程序

完整的模擬流程：

```
驗證參數 → 打印配置 → 初始化系統 → 逐時間步模擬 → 保存結果 → 輸出統計
```

**使用示例**:
```python
from main import main
success = main()  # 運行標準模擬
```

---

## 輸出結果

模擬完成後，在 `./output/simulation_result.csv` 中生成詳細結果。

**CSV 欄位**:

| 欄位 | 說明 | 單位 |
|------|------|------|
| time | 模擬時刻 | 小時 |
| available_power | 充電站可用功率 | kW |
| total_ev_load | EV 總負載 | kW |
| connected_ev_count | 已連接 EV 數量 | 台 |
| active_ev_count | 活躍 EV 數量 | 台 |
| avg_ev_soc | 平均 SOC | % |
| bus_voltage_pu | 母線電壓 (標幺值) | p.u. |
| bus_voltage_status | 母線狀態 | - |
| line_loading_rate | 線路負載率 | % |
| line_loading_status | 線路狀態 | - |
| transformer_loading_rate | 變壓器負載率 | % |
| total_loss_mw | 系統損耗 | MW |
| loss_rate | 損耗率 | % |
| charging_cost | 充電成本 | 元 |

---

## 使用示例

### 示例 1: 基本模擬 (24 小時)

```python
# config.py 保持默認配置
# 運行
python main.py
```

### 示例 2: 短期精細模擬 (6 小時，每 30 分鐘一步)

在 config.py 中修改：
```python
TIME_STEP = 0.5
SIMULATION_HOUR = 6
EVENT_TIME = 2
```

### 示例 3: 自定義 EV 和事件

在 main.py 的 `main_advanced()` 函數中修改。

---

## 高級用法

### 1. 自定義控制策略

```python
from controller import BaseController

class MyController(BaseController):
    def calculate_dispatch(self, current_time, event_manager=None):
        # 實現自己的分配邏輯
        active_evs = self.charging_station.get_active_evs(current_time)
        dispatch_plan = {}
        for ev in active_evs:
            # 自定義分配算法
            dispatch_plan[ev.id] = self.charging_station.available_power / len(active_evs)
        return dispatch_plan

# 使用
controller = MyController(charging_station)
```

### 2. 自定義事件

```python
from event import Event

class CustomEvent(Event):
    def __init__(self, event_id, trigger_time, custom_param):
        super(CustomEvent, self).__init__(
            event_id=event_id,
            event_type='custom',
            trigger_time=trigger_time,
            custom_param=custom_param
        )
```

### 3. 多事件場景

```python
em = EventManager()

# 添加多個事件
event1 = LoadReductionEvent(1, 10, 34, 300, 200, duration=2)
event2 = LoadReductionEvent(2, 15, 34, 300, 100, duration=1)

em.add_event(event1)
em.add_event(event2)
```

---

## 常見問題 (FAQ)

### Q1: 如何導入真實的 PSSE API？

在 `psse_interface.py` 中，將演示代碼替換為實際 API 調用：

```python
import psspy

def load_case(self, case_path=None):
    if case_path is not None:
        self.case_path = case_path
    
    try:
        psspy.open(self.case_path)
        self.is_case_loaded = True
        return True
    except Exception as e:
        print(u"加載算例失敗: %s" % str(e))
        return False
```

### Q2: 電壓沒有更新？

確保：
1. PSSE 算例已正確加載
2. 負載已正確更新 (`update_load()`)
3. 潮流計算已執行 (`run_powerflow()`)

### Q3: 如何自定義 EV 生成方式？

編輯 `utils.generate_ev_fleet()` 函數或在 main.py 中手動創建 EV。

### Q4: CSV 輸出文件位置在哪？

默認位置: `./output/simulation_result.csv`

可在 config.py 中修改：
```python
OUTPUT_DIR = './output/'
OUTPUT_FILENAME = 'simulation_result.csv'
```

---

## 性能優化建議

1. **減少 PSSE 計算頻率**: 不是每個時間步都調用潮流計算
2. **使用 DC 潮流**: 在 `PSSEInterface` 中設置 `power_flow_type='DC'`
3. **簡化模型**: 減少 EV 數量或增大時間步長進行初期測試
4. **並行化**: 使用 multiprocessing 並行計算多個場景

---

## 擴展方向

### 已預留的接口 (可實現)

1. **優先級控制**: 實現 `PriorityController._dispatch_priority()`
2. **PSO 優化**: 實現 `PSOController.calculate_dispatch()`
3. **MPC 控制**: 實現 `MPCController.calculate_dispatch()`
4. **強化學習**: 實現 `RLController.calculate_dispatch()`
5. **新事件類型**: 在 `event.py` 中添加

### 系統集成

1. **實時 GUI**: 使用 tkinter 或 PyQt
2. **數據可視化**: 集成 matplotlib 或 plotly
3. **數據庫儲存**: 使用 SQLite 或 MySQL
4. **Web 接口**: 使用 Flask 或 Django

---

## 代碼規範

本項目遵循以下規範：

- **Python 版本**: Python 2.7
- **編碼**: UTF-8 (中文註解)
- **風格**: PEP 8 (含中文註解)
- **文檔**: 完整的中文 docstring

---

## 測試用例

運行測試演示：

```bash
python test_demo.py
```

包含以下演示：
- EV 模型演示
- 充電站演示
- PSSE 接口演示
- 事件管理演示
- 控制策略演示
- 日誌記錄演示
- 工具函數演示

---

## 參考資源

- IEEE 33 Bus 系統: https://en.wikipedia.org/wiki/IEEE_33_bus_system
- PSSE 用戶指南: PSSE 官方文檔
- 粒子群優化 (PSO): Kennedy & Eberhart (1995)
- 强化學習基礎: Sutton & Barto (2018)

---

## 許可證

本項目供學術研究和教育用途使用。

---

## 作者信息

資深工程師 - 熟悉 Python 2.7、PSSE API、電力系統、最佳化演算法

---

**最後更新**: 2026-06-28

**版本**: 1.0 (完整功能版)

