# -*- coding: utf-8 -*-
"""
模塊驗證腳本 (Module Verification Script)
=====================================
功能: 驗證所有模塊是否能正確加載
"""

import sys

def verify_modules():
    """
    驗證所有模塊是否能正確導入
    """
    print(u'\n' + u'='*60)
    print(u'模塊驗證')
    print(u'='*60)
    
    modules = [
        'config',
        'ev',
        'charging_station',
        'psse_interface',
        'event',
        'controller',
        'logger',
        'utils',
        'main'
    ]
    
    failed = []
    
    for module_name in modules:
        try:
            __import__(module_name)
            print(u'✓ %s 模塊加載成功' % module_name)
        except ImportError as e:
            print(u'✗ %s 模塊加載失敗: %s' % (module_name, str(e)))
            failed.append(module_name)
        except Exception as e:
            print(u'✗ %s 模塊錯誤: %s' % (module_name, str(e)))
            failed.append(module_name)
    
    print(u'='*60)
    
    if failed:
        print(u'\n[失敗] 以下模塊加載失敗: %s' % ', '.join(failed))
        return False
    else:
        print(u'\n[成功] 所有模塊都已成功加載')
        return True


def verify_functions():
    """
    驗證主要函數是否存在
    """
    print(u'\n' + u'='*60)
    print(u'函數驗證')
    print(u'='*60)
    
    try:
        from config import *
        print(u'✓ config 配置參數已加載')
        
        from ev import EV
        print(u'✓ EV 類已加載')
        
        from charging_station import ChargingStation
        print(u'✓ ChargingStation 類已加載')
        
        from psse_interface import PSSEInterface
        print(u'✓ PSSEInterface 類已加載')
        
        from event import EventManager, LoadReductionEvent
        print(u'✓ EventManager 和 LoadReductionEvent 類已加載')
        
        from controller import create_controller
        print(u'✓ create_controller 函數已加載')
        
        from logger import Logger
        print(u'✓ Logger 類已加載')
        
        from utils import generate_ev_fleet, validate_simulation_parameters
        print(u'✓ 工具函數已加載')
        
        from main import main
        print(u'✓ main 主程序已加載')
        
        print(u'='*60)
        print(u'\n[成功] 所有主要類和函數都已存在')
        return True
    
    except Exception as e:
        print(u'='*60)
        print(u'\n[失敗] 類或函數加載失敗: %s' % str(e))
        return False


def test_basic_creation():
    """
    測試基本對象創建
    """
    print(u'\n' + u'='*60)
    print(u'基本對象創建測試')
    print(u'='*60)
    
    try:
        from ev import EV
        from charging_station import ChargingStation
        from psse_interface import PSSEInterface
        from event import EventManager
        from controller import create_controller
        from logger import Logger
        
        # 創建 EV
        ev = EV(1, 6, 10, 0.3, 0.9)
        print(u'✓ EV 對象創建成功: %s' % ev)
        
        # 創建充電站
        station = ChargingStation(34, 300)
        station.add_ev(ev)
        print(u'✓ ChargingStation 對象創建成功: %s' % station)
        
        # 創建 PSSE 接口
        psse = PSSEInterface()
        print(u'✓ PSSEInterface 對象創建成功: %s' % psse)
        
        # 創建事件管理器
        em = EventManager()
        print(u'✓ EventManager 對象創建成功: %s' % em)
        
        # 創建控制器
        controller = create_controller(station, 'equal_sharing')
        print(u'✓ 控制器對象創建成功: %s' % controller)
        
        # 創建日誌記錄器
        logger = Logger(level='INFO')
        print(u'✓ Logger 對象創建成功: %s' % logger)
        
        print(u'='*60)
        print(u'\n[成功] 所有基本對象都已創建成功')
        return True
    
    except Exception as e:
        print(u'='*60)
        print(u'\n[失敗] 對象創建失敗: %s' % str(e))
        import traceback
        traceback.print_exc()
        return False


def main():
    """
    運行所有驗證測試
    """
    print(u'\n' + u'#'*60)
    print(u'# EV 充電站模擬系統 - 完整性驗證')
    print(u'#'*60)
    
    results = []
    
    # 1. 模塊驗證
    result1 = verify_modules()
    results.append(result1)
    
    # 2. 函數驗證
    result2 = verify_functions()
    results.append(result2)
    
    # 3. 基本對象創建測試
    result3 = test_basic_creation()
    results.append(result3)
    
    # 總結
    print(u'\n' + u'#'*60)
    print(u'# 驗證結果總結')
    print(u'#'*60)
    
    if all(results):
        print(u'\n✓ [成功] 系統驗證完成，所有測試都通過了！')
        print(u'\n你現在可以運行模擬:')
        print(u'  python main.py          # 運行模擬')
        print(u'  python test_demo.py     # 運行演示')
        return True
    else:
        print(u'\n✗ [失敗] 系統驗證失敗，請檢查錯誤信息')
        return False


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
