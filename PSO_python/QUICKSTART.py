# -*- coding: utf-8 -*-
"""
快速開始指南 (QUICKSTART)
"""

u"""
═════════════════════════════════════════════════════════════════
    EV 充電站 PSSE 聯合模擬系統 - 快速開始指南
═════════════════════════════════════════════════════════════════

【第 1 步】驗證系統

    運行驗證腳本，確保所有模塊都已正確加載：
    
    > python verify.py
    
    如果看到 "✓ [成功] 系統驗證完成"，說明系統已準備好。

═════════════════════════════════════════════════════════════════

【第 2 步】查看演示

    運行演示腳本，了解各個模塊的功能：
    
    > python test_demo.py
    
    這會展示：
    ✓ EV 模型使用
    ✓ 充電站管理
    ✓ PSSE 接口查詢
    ✓ 事件管理
    ✓ 控制策略
    ✓ 日誌記錄
    ✓ 工具函數

═════════════════════════════════════════════════════════════════

【第 3 步】運行標準模擬

    執行完整的 24 小時模擬：
    
    > python main.py
    
    程序將：
    1. 驗證所有配置參數
    2. 初始化 IEEE 33 Bus 系統
    3. 生成 20 台 EV
    4. 模擬 24 小時的充電過程
    5. 在第 10 小時模擬 300kW → 200kW 的降載事件
    6. 使用平均分配策略重新分配功率
    7. 記錄所有數據並保存到 CSV
    
    結果保存位置：./output/simulation_result.csv

═════════════════════════════════════════════════════════════════

【第 4 步】自定義模擬

    編輯 config.py 修改參數：
    
    # 改變模擬時長
    SIMULATION_HOUR = 48
    
    # 改變時間步長
    TIME_STEP = 0.5  # 30 分鐘
    
    # 改變事件觸發時間
    EVENT_TIME = 15
    
    # 改變初始功率
    INITIAL_POWER = 400
    REDUCED_POWER = 250
    
    # 改變控制策略
    CONTROL_STRATEGY = 'priority'  # 或 'pso', 'mpc', 'rl'
    
    然後運行：
    > python main.py

═════════════════════════════════════════════════════════════════

【第 5 步】自定義高級模擬

    編輯 main.py 的 main_advanced() 函數來：
    
    1. 添加多個不同時間的降載事件
    2. 自定義 EV 生成參數
    3. 使用不同的控制策略
    4. 設置條件觸發和響應
    
    然後在 main.py 最後改為：
    
    if __name__ == '__main__':
        success = main_advanced()  # 改為 main_advanced()
        exit(0 if success else 1)
    
    再運行：
    > python main.py

═════════════════════════════════════════════════════════════════

【項目結構說明】

config.py              配置文件 - 修改這裡改變模擬參數
ev.py                 EV 模型 - 定義電動車類
charging_station.py   充電站 - 定義充電站和功率分配
psse_interface.py     PSSE 接口 - 與電力系統模擬軟件交互
event.py              事件管理 - 定義和管理事件
controller.py         控制策略 - 實現不同的功率分配算法
logger.py             日誌記錄 - 記錄和保存結果
utils.py              工具函數 - 提供輔助功能
main.py               主程序 - 完整的模擬流程

test_demo.py          演示腳本 - 展示各個模塊的用法
verify.py             驗證腳本 - 驗證系統是否正確安裝

output/               輸出目錄 - 存放模擬結果 CSV 文件
README.md             完整文檔
.gitignore            Git 忽略文件

═════════════════════════════════════════════════════════════════

【常見命令】

# 驗證系統
python verify.py

# 查看演示
python test_demo.py

# 運行模擬
python main.py

# 在 Python 中調用
python
>>> from main import main
>>> success = main()

═════════════════════════════════════════════════════════════════

【輸出結果格式】

模擬完成後，在 output/ 目錄下生成 simulation_result.csv

主要欄位：
- time:                     模擬時刻 (小時)
- available_power:          充電站可用功率 (kW)
- total_ev_load:            EV 總負載 (kW)
- connected_ev_count:       已連接 EV 數
- active_ev_count:          活躍 EV 數
- avg_ev_soc:               平均 SOC (%)
- bus_voltage_pu:           母線電壓 (p.u.)
- line_loading_rate:        線路負載率
- transformer_loading_rate: 變壓器負載率
- total_loss_mw:            系統損耗 (MW)
- charging_cost:            充電成本 (元)

═════════════════════════════════════════════════════════════════

【故障排除】

Q: 導入錯誤 (ImportError)？
A: 確保 Python 2.7 已安裝，或檢查 PSSE/PSSPY 是否正確安裝

Q: 如何使用實際的 PSSE 算例？
A: 編輯 config.py 中的 PSSE_CASE_PATH，指向你的算例文件
   然後在 psse_interface.py 中取消註釋實際的 PSSE API 調用

Q: 如何實現自己的控制策略？
A: 在 controller.py 中創建新的控制器類，繼承 BaseController

Q: 結果保存在哪裡？
A: ./output/simulation_result.csv

═════════════════════════════════════════════════════════════════

【技術詳情】

Python 版本：    Python 2.7
主要庫：        PSSPY (PSSE Python API)
編碼方式：      UTF-8
命名規範：      PEP 8 (含中文註解)
文檔風格：      中文 docstring

═════════════════════════════════════════════════════════════════

【進階用法】

1. 並行運行多個模擬場景
2. 在實際項目中集成
3. 實現自定義優化算法 (PSO, MPC, RL)
4. 集成實時可視化
5. 連接到數據庫存儲結果

詳見 README.md 中的 "高級用法" 部分

═════════════════════════════════════════════════════════════════

有任何問題，請查看：

1. README.md        - 完整文檔
2. 各個模塊的 docstring  - 詳細說明
3. test_demo.py     - 使用示例

祝你使用愉快！

═════════════════════════════════════════════════════════════════
"""

if __name__ == '__main__':
    # 打印快速開始指南
    import sys
    if sys.version_info[0] == 2:
        # Python 2
        guide = u"""
═════════════════════════════════════════════════════════════════
    EV 充電站 PSSE 聯合模擬系統 - 快速開始指南
═════════════════════════════════════════════════════════════════

【第 1 步】驗證系統

    python verify.py

【第 2 步】查看演示

    python test_demo.py

【第 3 步】運行標準模擬

    python main.py

【第 4 步】查看結果

    輸出文件：./output/simulation_result.csv

═════════════════════════════════════════════════════════════════

詳見 README.md 和各模塊的 docstring

═════════════════════════════════════════════════════════════════
        """
        print(guide.encode('utf-8'))
    else:
        # Python 3
        print(__doc__)
