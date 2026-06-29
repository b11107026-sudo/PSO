# -*- coding: utf-8 -*-
# -*- coding: utf-8 -*-
"""
配置文件 (Configuration File)
=====================================
功能: 集中管理所有系統參數和配置

本文件包含以下配置類別:
1. IEEE 33 Bus 配電系統參數
2. EV 充電站功率參數
3. 事件參數設定
4. 模擬時間參數
5. EV 相關參數
6. 控制策略參數
7. 電費和成本參數
8. PSSE 接口參數
9. 輸出和日誌參數
10. 時間分佈參數
11. 系統安全限制
12. 優化算法參數
13. 調試參數

所有參數都可以根據實際需求進行修改。
"""

# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║ 1. IEEE 33 Bus 配電系統參數                                                 ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

BUS_EV = 34                          # EV 充電站所連接的母線編號
                                     # IEEE 33 Bus 系統標準配置

BASE_VOLTAGE = 12.66                 # 基礎電壓 (kV)
                                     # IEEE 33 Bus 的標稱電壓
                                     
BASE_POWER = 100.0                   # 基礎功率 (MVA)
                                     # 潮流計算中的基準功率
                                     
SYSTEM_FREQUENCY = 50.0              # 系統頻率 (Hz)
                                     # 中國標準電網頻率

TOTAL_BUS_COUNT = 33                 # IEEE 33 Bus 系統的總母線數
                                     # 不包括 EV 充電站所在的 Bus 34

# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║ 2. EV 充電站功率參數                                                        ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

INITIAL_POWER = 300                  # 初始供電功率 (kW)
                                     # 正常情況下充電站的可用功率

REDUCED_POWER = 200                  # 降載後功率 (kW)
                                     # 事件發生時功率降低至此值

POWER_LOSS_DURING_EVENT = INITIAL_POWER - REDUCED_POWER  # 功率損失 (kW)
                                     # = 300 - 200 = 100 kW
                                     
POWER_UNIT = 1.0                     # 功率計算單位 (kW)
                                     # 所有功率值的基本單位

MIN_CHARGING_POWER = 5.0             # 最小分配功率 (kW)
                                     # 低於此值的 EV 不分配功率

# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║ 3. 事件參數設定                                                             ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

EVENT_TIME = 10                      # 事件發生時間 (小時)
                                     # 在第 10 小時發生功率降載事件

EVENT_TYPE = 'load_reduction'        # 事件類型
                                     # 可選值: 'load_reduction', 'bus_outage', 'line_outage'

EVENT_DURATION = None                # 事件持續時間 (小時)
                                     # None 表示事件持續到模擬結束

EVENT_COUNT = 1                      # 同時進行的事件數量

# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║ 4. 模擬時間參數                                                             ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

TIME_STEP = 1                        # 時間步長 (小時)
                                     # 每次迭代的時間間隔
                                     # 可以改為 0.5 (30分鐘) 或 0.25 (15分鐘)

SIMULATION_HOUR = 24                 # 總模擬時間 (小時)
                                     # 通常模擬一個完整的工作日

TOTAL_TIME_STEPS = int(SIMULATION_HOUR / TIME_STEP)  # 總時間步數
                                     # = 24 / 1 = 24 步

SIMULATION_START_TIME = 0            # 模擬開始時間 (小時)
                                     # 通常從 0 點開始

SIMULATION_END_TIME = SIMULATION_HOUR # 模擬結束時間 (小時)
                                     # = 24 小時

# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║ 5. EV (電動車) 相關參數                                                     ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

# ---- EV 電池特性 ----
EV_BATTERY_CAPACITY = 60.0           # 電池容量 (kWh)
                                     # 典型電動車的電池容量

EV_MAX_CHARGING_POWER = 50.0         # 最大充電功率 (kW)
                                     # 單台 EV 最大充電速率
                                     
EV_MIN_CHARGING_POWER = 0.0          # 最小充電功率 (kW)
                                     # 低於此值視為不充電

EV_RATED_POWER = 7.0                 # 額定充電功率 (kW)
                                     # AC 充電樁的典型功率

CHARGING_EFFICIENCY = 0.95           # 充電效率
                                     # 考慮變壓器和充電器損耗

# ---- EV SOC (State of Charge) 參數 ----
SOC_MIN = 0.2                        # 最小 SOC (20%)
                                     # EV 不能放電至此以下

SOC_MAX = 1.0                        # 最大 SOC (100%)
                                     # EV 完全充滿的狀態

SOC_DELTA = 0.01                     # SOC 變化最小值
                                     # 用於判斷 SOC 變化

# ---- EV 數量和類型 ----
DEFAULT_EV_COUNT = 20                # 默認 EV 數量
                                     # 模擬中使用的 EV 數量

EV_TYPES = 1                         # EV 類型數量
                                     # 1 表示所有 EV 相同

# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║ 6. 控制策略參數                                                             ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

CONTROL_STRATEGY = 'equal_sharing'   # 當前使用的控制策略
                                     # 可選值:
                                     # 'equal_sharing' - 平均分配 (已實現)
                                     # 'priority' - 優先級分配 (預留)
                                     # 'pso' - 粒子群優化 (預留)
                                     # 'mpc' - 模型預測控制 (預留)
                                     # 'rl' - 強化學習 (預留)

CONTROL_UPDATE_INTERVAL = 1          # 控制策略更新間隔 (時間步)
                                     # 每隔多少個時間步更新一次策略

# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║ 7. 電費和成本參數                                                           ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

ELECTRICITY_PRICE = 3.0              # 電費 (元/kWh)
                                     # 從電網購入電力的價格

TRANSFORMER_COST = 0.1               # 變壓器成本係數 (元/kVAr)
                                     # 無功功率補償成本

PEAK_HOUR_MULTIPLIER = 1.5           # 峰值時段電費倍數
                                     # 高峰期電費上漲倍數

OFF_PEAK_HOUR_MULTIPLIER = 0.7       # 低谷時段電費倍數
                                     # 低谷期電費下降倍數

# ---- 成本罰值 ----
VOLTAGE_PENALTY = 1.0                # 電壓越限罰值係數
                                     # 電壓偏離標準時的罰值

LOSS_PENALTY = 0.5                   # 損耗罰值係數
                                     # 系統損耗的罰值

CONGESTION_PENALTY = 10.0            # 線路擁塞罰值係數
                                     # 線路負載過高的罰值

UNMET_DEMAND_PENALTY = 100.0         # 需求未滿足罰值係數
                                     # 無法滿足 EV 充電需求的罰值

# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║ 8. PSSE 接口參數                                                            ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

PSSE_CASE_PATH = './IEEE33_case.sav' # PSSE 算例文件路徑
                                     # IEEE 33 Bus 系統的 PSSE 算例

POWER_FLOW_TYPE = 'AC'               # 潮流計算類型
                                     # 'AC' - AC 潮流 (精確但耗時)
                                     # 'DC' - DC 潮流 (快速但近似)

POWER_FLOW_TOLERANCE = 1e-6          # 潮流計算收斂精度
                                     # 更小的值表示精度更高

POWER_FLOW_MAX_ITERATIONS = 100      # 潮流計算最大迭代次數
                                     # 超過此次數則視為不收斂

PSSE_FLAT_START = False              # 是否使用平坦啟動
                                     # True: 所有母線初始電壓為 1.0∠0°

# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║ 9. 輸出和日誌參數                                                           ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

OUTPUT_DIR = './output/'             # 輸出目錄
                                     # 模擬結果存放的目錄

OUTPUT_FILENAME = 'simulation_result.csv'  # 輸出文件名
                                     # CSV 格式的結果文件

LOGGER_LEVEL = 'INFO'                # 日誌級別
                                     # 可選值: 'DEBUG', 'INFO', 'WARNING', 'ERROR'
                                     # DEBUG: 輸出所有信息 (詳細)
                                     # INFO: 輸出主要信息 (默認)
                                     # WARNING: 只輸出警告信息
                                     # ERROR: 只輸出錯誤信息

ENABLE_PLOT = True                   # 是否生成圖表
                                     # True: 生成 matplotlib 圖表
                                     # False: 不生成圖表

SAVE_DETAILED_LOG = False            # 是否保存詳細日誌
                                     # True: 記錄每個 EV 的詳細信息

RESULT_DECIMAL_PLACES = 4            # 結果小數位數
                                     # 決定 CSV 中數字的精度

# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║ 10. EV 到達和離開時間分佈參數                                              ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

EV_ARRIVAL_TIME_START = 6            # EV 最早到達時間 (小時)
                                     # 模擬通常在早上 6 點開始有 EV 到達

EV_ARRIVAL_TIME_END = 20             # EV 最晚到達時間 (小時)
                                     # 晚上 8 點後不再有新 EV 到達

EV_STAY_DURATION = 4                 # EV 平均停留時間 (小時)
                                     # EV 在充電站的平均停留時間

EV_STAY_DURATION_MIN = 2             # 最小停留時間 (小時)
EV_STAY_DURATION_MAX = 8             # 最大停留時間 (小時)

# ---- EV 初始 SOC 分佈 ----
EV_INITIAL_SOC_MIN = 0.2             # 初始 SOC 最小值 (20%)
                                     # EV 到達時的最低電量
                                     
EV_INITIAL_SOC_MAX = 0.8             # 初始 SOC 最大值 (80%)
                                     # EV 到達時的最高電量

EV_INITIAL_SOC_MEAN = 0.5            # 初始 SOC 平均值 (50%)
EV_INITIAL_SOC_STD = 0.2             # 初始 SOC 標準差

# ---- EV 目標 SOC 分佈 ----
EV_TARGET_SOC_MIN = 0.8              # 目標 SOC 最小值 (80%)
                                     # EV 充電的最低目標
                                     
EV_TARGET_SOC_MAX = 1.0              # 目標 SOC 最大值 (100%)
                                     # EV 充電的最高目標

EV_TARGET_SOC_MEAN = 0.9             # 目標 SOC 平均值 (90%)
EV_TARGET_SOC_STD = 0.05             # 目標 SOC 標準差

# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║ 11. 系統安全限制                                                            ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

# ---- 母線電壓限制 ----
MAX_BUS_VOLTAGE = 1.1                # 最大母線電壓 (p.u.)
                                     # 110% 額定電壓
                                     
MIN_BUS_VOLTAGE = 0.9                # 最小母線電壓 (p.u.)
                                     # 90% 額定電壓
                                     
NOMINAL_BUS_VOLTAGE = 1.0            # 額定母線電壓 (p.u.)

VOLTAGE_REGULATION_BAND = 0.05       # 電壓調節帶 (p.u.)
                                     # 允許的電壓波動範圍

# ---- 線路和變壓器限制 ----
MAX_LINE_LOADING = 0.95              # 最大線路負載率
                                     # 95% 額定容量
                                     
MAX_TRANSFORMER_LOADING = 0.95       # 最大變壓器負載率
                                     # 95% 額定容量

MIN_THERMAL_MARGIN = 0.05            # 最小熱餘度 (5%)
                                     # 保留的安全裕度

# ---- 功率限制 ----
MAX_REACTIVE_POWER = 0.3             # 最大無功功率比例
                                     # 無功功率不超過有功功率的 30%

# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║ 12. 優化算法參數                                                            ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

# ---- PSO (粒子群優化) 參數 ----
PSO_PARTICLE_COUNT = 20              # PSO 粒子數量
PSO_ITERATION_COUNT = 50             # PSO 迭代次數
PSO_INERTIA_WEIGHT = 0.7             # PSO 慣性權重
PSO_COGNITIVE_PARAMETER = 1.5        # PSO 認知參數 (c1)
PSO_SOCIAL_PARAMETER = 1.5           # PSO 社會參數 (c2)

# ---- MPC (模型預測控制) 參數 ----
MPC_PREDICTION_HORIZON = 3           # MPC 預測時域 (時間步)
MPC_CONTROL_HORIZON = 1              # MPC 控制時域 (時間步)
MPC_TOLERANCE = 1e-4                 # MPC 收斂精度

# ---- RL (強化學習) 參數 ----
RL_LEARNING_RATE = 0.01              # RL 學習率
RL_DISCOUNT_FACTOR = 0.99            # RL 折扣因子
RL_EXPLORATION_RATE = 0.1            # RL 探索率 (epsilon-greedy)
RL_EPSILON_DECAY = 0.995             # RL epsilon 衰減率

# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║ 13. 調試參數                                                                ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

DEBUG_MODE = False                   # 是否啟用調試模式
                                     # True: 輸出詳細調試信息

VERBOSE_OUTPUT = False               # 是否輸出詳細信息
                                     # True: 每個時間步都輸出詳細信息

RANDOM_SEED = 42                     # 隨機種子
                                     # 用於複現結果，None 表示隨機

PROFILE_EXECUTION = False            # 是否進行性能分析
                                     # True: 記錄程序執行時間

VALIDATE_INPUT = True                # 是否驗證輸入參數
                                     # True: 檢查所有參數的合理性

ASSERT_ON_ERROR = False              # 遇到錯誤時是否中止
                                     # True: 遇到錯誤立即中止
                                     # False: 記錄錯誤繼續執行

# ═══════════════════════════════════════════════════════════════════════════════
# 計算派生參數 (基於上述基本參數計算)
# ═══════════════════════════════════════════════════════════════════════════════

# ---- 時間相關 ----
TOTAL_SECONDS = int(SIMULATION_HOUR * 3600)  # 總模擬秒數
TIME_STEP_MINUTES = int(TIME_STEP * 60)      # 時間步 (分鐘)
TIME_STEP_SECONDS = int(TIME_STEP * 3600)    # 時間步 (秒)

# ---- 功率相關 ----
POWER_PER_EV = INITIAL_POWER / DEFAULT_EV_COUNT  # 平均每台 EV 的功率
                                     # 用於初始設定

ENERGY_PER_TIMESTEP = INITIAL_POWER * TIME_STEP / 1000.0  # 每時間步能量 (MWh)

# ---- SOC 相關 ----
SOC_RANGE = EV_TARGET_SOC_MAX - EV_INITIAL_SOC_MIN  # SOC 變化範圍

# ═══════════════════════════════════════════════════════════════════════════════
# 參數驗證 (確保配置有效)
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == '__main__':
    u"""
    測試配置文件的有效性
    """
    import sys

    # 驗證基本參數
    errors = []

    if INITIAL_POWER <= 0:
        errors.append(u'INITIAL_POWER 必須大於 0')
    if REDUCED_POWER < 0 or REDUCED_POWER > INITIAL_POWER:
        errors.append(u'REDUCED_POWER 必須在 [0, INITIAL_POWER] 之間')
    if TIME_STEP <= 0:
        errors.append(u'TIME_STEP 必須大於 0')
    if SIMULATION_HOUR <= 0:
        errors.append(u'SIMULATION_HOUR 必須大於 0')
    if EVENT_TIME < 0 or EVENT_TIME > SIMULATION_HOUR:
        errors.append(u'EVENT_TIME 必須在 [0, SIMULATION_HOUR] 之間')
    if EV_BATTERY_CAPACITY <= 0:
        errors.append(u'EV_BATTERY_CAPACITY 必須大於 0')
    if EV_MAX_CHARGING_POWER <= 0:
        errors.append(u'EV_MAX_CHARGING_POWER 必須大於 0')
    if not (0 <= EV_INITIAL_SOC_MIN <= 1):
        errors.append(u'EV_INITIAL_SOC_MIN 必須在 [0, 1] 之間')
    if not (0 <= EV_INITIAL_SOC_MAX <= 1):
        errors.append(u'EV_INITIAL_SOC_MAX 必須在 [0, 1] 之間')
    if EV_INITIAL_SOC_MIN > EV_INITIAL_SOC_MAX:
        errors.append(u'EV_INITIAL_SOC_MIN 不能大於 EV_INITIAL_SOC_MAX')
    if MIN_BUS_VOLTAGE >= MAX_BUS_VOLTAGE:
        errors.append(u'MIN_BUS_VOLTAGE 必須小於 MAX_BUS_VOLTAGE')

    if errors:
        print(u'✗ 驗證失敗，發現以下錯誤：\n')
        for i, error in enumerate(errors, 1):
            print(u'  %d. %s' % (i, error))
        sys.exit(1)
    else:
        print(u'✓ 所有配置參數驗證通過\n')

        # 打印主要參數
        print(u'主要配置參數摘要：')
        print(u'-' * 70)
        print(u'模擬時長: %d 小時' % SIMULATION_HOUR)
        print(u'時間步長: %d 小時 (%d 分鐘)' % (TIME_STEP, TIME_STEP_MINUTES))
        print(u'總時間步數: %d' % TOTAL_TIME_STEPS)
        print(u'')
        print(u'初始功率: %.0f kW' % INITIAL_POWER)
        print(u'降載後功率: %.0f kW' % REDUCED_POWER)
        print(u'功率損失: %.0f kW' % POWER_LOSS_DURING_EVENT)
        print(u'')
        print(u'EV 電池容量: %.1f kWh' % EV_BATTERY_CAPACITY)
        print(u'最大充電功率: %.1f kW' % EV_MAX_CHARGING_POWER)
        print(u'充電效率: %.2f%%' % (CHARGING_EFFICIENCY * 100))
        print(u'')
        print(u'控制策略: %s' % CONTROL_STRATEGY)
        print(u'事件類型: %s' % EVENT_TYPE)
        print(u'事件觸發時間: 第 %d 小時' % EVENT_TIME)
        print(u'-' * 70 + u'\n')

        print(u'✓ 配置文件已準備就緒，可以開始模擬\n')
