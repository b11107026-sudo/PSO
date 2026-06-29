# -*- coding: utf-8 -*-
"""
控制策略模組 (Controller Module)
=====================================
功能: 定義和實現充電功率控制策略
- 基類控制器
- 平均分配控制器
- 預留接口: 優先級、PSO、MPC、RL
"""

import random
import config
from charging_station import ChargingStation


class BaseController(object):
    """
    基礎控制器類
    ============================================
    功能: 所有控制策略的基類，定義統一接口
    
    屬性:
        - charging_station: 被控制的充電站
        - strategy_name: 控制策略名稱
    """
    
    def __init__(self, charging_station, strategy_name='base'):
        """
        初始化基礎控制器
        
        參數:
            charging_station (ChargingStation): 要控制的充電站對象
            strategy_name (str): 策略名稱
        """
        self.charging_station = charging_station
        self.strategy_name = strategy_name
        self.control_history = []
    
    def calculate_dispatch(self, current_time, event_manager=None):
        """
        計算功率分配方案
        
        功能: 子類應實現該方法
        
        參數:
            current_time (float): 當前時間 (小時)
            event_manager (EventManager): 事件管理器，可用於響應事件
        
        返回:
            dict: 分配方案 {ev_id: power_kw}
        """
        raise NotImplementedError(u"子類必須實現 calculate_dispatch 方法")
    
    def execute(self, current_time, event_manager=None):
        """
        執行控制策略
        
        功能:
            1. 計算分配方案
            2. 應用於充電站
            3. 記錄歷史
        
        參數:
            current_time (float): 當前時間 (小時)
            event_manager (EventManager): 事件管理器
        
        返回:
            dict: 分配結果
        """
        # 計算分配方案
        dispatch_plan = self.calculate_dispatch(current_time, event_manager)
        self.charging_station.current_dispatch_strategy = self.strategy_name
        
        # 應用於充電站
        if dispatch_plan:
            result = self._apply_dispatch_plan(dispatch_plan)
        else:
            result = self.charging_station.dispatch(current_time, self.strategy_name)
        
        # 記錄歷史
        self.control_history.append({
            'time': current_time,
            'strategy': self.strategy_name,
            'available_power': self.charging_station.available_power,
            'result': result
        })
        
        return result

    def _apply_dispatch_plan(self, dispatch_plan):
        """
        將計算出的分配方案應用到充電站中的 EV
        
        參數:
            dispatch_plan (dict): {ev_id: assigned_power}
        
        返回:
            dict: 實際分配結果 {ev_id: actual_power}
        """
        result = {}
        for ev_id, power in dispatch_plan.items():
            ev = self.charging_station.get_ev_by_id(ev_id)
            if ev is not None:
                assigned_power = ev.set_charging_power(power)
                result[ev_id] = assigned_power
        return result

    def _estimate_needed_power(self, ev):
        """
        計算當前 EV 所需的最小充電功率
        
        參數:
            ev (EV): 電動車對象
        
        返回:
            float: 建議分配功率 (kW)
        """
        remaining_energy = ev.get_remaining_energy()
        if remaining_energy <= 0:
            return 0.0
        needed_power = remaining_energy / (config.TIME_STEP * config.CHARGING_EFFICIENCY)
        return min(ev.max_charging_power, needed_power)

    def _normalize_allocations(self, allocations, max_powers, total_available):
        """
        將分配值歸一化，滿足 EV 最大功率和總可用功率限制
        """
        normalized = []
        for idx, value in enumerate(allocations):
            limited = max(0.0, min(value, max_powers[idx]))
            normalized.append(limited)

        total = sum(normalized)
        if total <= total_available or total <= 0.0:
            return normalized

        scale = total_available / total
        return [value * scale for value in normalized]
    
    def __repr__(self):
        """
        控制器字符串表示
        
        返回:
            str: 控制器信息的簡潔表示
        """
        return u'BaseController(strategy=%s)' % self.strategy_name


class EqualSharingController(BaseController):
    """
    平均分配控制器
    ============================================
    功能: 實現平均分配策略
    
    策略:
        將可用功率平均分配給所有活躍的 EV
    """
    
    def __init__(self, charging_station):
        """
        初始化平均分配控制器
        
        參數:
            charging_station (ChargingStation): 要控制的充電站對象
        """
        super(EqualSharingController, self).__init__(
            charging_station, 
            strategy_name='equal_sharing'
        )
    
    def calculate_dispatch(self, current_time, event_manager=None):
        """
        計算平均分配方案
        
        功能:
            1. 獲取所有活躍 EV
            2. 將可用功率平均分配
            3. 返回分配方案
        
        參數:
            current_time (float): 當前時間 (小時)
            event_manager (EventManager): 事件管理器 (未使用)
        
        返回:
            dict: 分配方案 {ev_id: power_kw}
        """
        # 獲取所有活躍 EV
        active_evs = self.charging_station.get_active_evs(current_time)
        
        if not active_evs:
            return {}
        
        # 平均分配
        power_per_ev = self.charging_station.available_power / len(active_evs)
        
        dispatch_plan = {}
        for ev in active_evs:
            dispatch_plan[ev.id] = power_per_ev
        
        return dispatch_plan
    
    def __repr__(self):
        """
        平均分配控制器字符串表示
        
        返回:
            str: 控制器信息的簡潔表示
        """
        return u'EqualSharingController(strategy=%s)' % self.strategy_name


class PriorityController(BaseController):
    """
    優先級控制器 (預留實現)
    ============================================
    功能: 根據優先級進行功率分配
    
    優先級因子:
        - SOC 低的 EV 優先級高
        - 即將離開的 EV 優先級高
        - 到達較早的 EV 優先級高
    """
    
    def __init__(self, charging_station):
        """
        初始化優先級控制器
        
        參數:
            charging_station (ChargingStation): 要控制的充電站對象
        """
        super(PriorityController, self).__init__(
            charging_station,
            strategy_name='priority'
        )
    
    def calculate_priority(self, ev, current_time):
        """
        計算單個 EV 的優先級
        
        參數:
            ev (EV): 電動車對象
            current_time (float): 當前時間
        
        返回:
            float: 優先級分數 (越高越優先)
        """
        # TODO: 實現優先級計算
        # 簡單示例: 優先級 = (1 - SOC) + 緊急程度因子
        priority = (1.0 - ev.soc)
        
        # 時間緊迫因子
        time_left = ev.departure_time - current_time
        if time_left < 1.0:
            priority *= 1.5  # 即將離開，提高優先級
        
        return priority
    
    def calculate_dispatch(self, current_time, event_manager=None):
        """
        計算優先級分配方案
        
        參數:
            current_time (float): 當前時間
            event_manager (EventManager): 事件管理器
        
        返回:
            dict: 分配方案
        """
        active_evs = self.charging_station.get_active_evs(current_time)
        if not active_evs:
            return {}

        sorted_evs = sorted(
            active_evs,
            key=lambda ev: self.calculate_priority(ev, current_time),
            reverse=True
        )

        remaining_power = self.charging_station.available_power
        dispatch_plan = {}

        for ev in sorted_evs:
            required_power = self._estimate_needed_power(ev)
            if required_power <= 0.0 or remaining_power <= 0.0:
                dispatch_plan[ev.id] = 0.0
                continue

            assigned = min(required_power, remaining_power)
            if assigned < ev.min_charging_power:
                assigned = 0.0

            dispatch_plan[ev.id] = assigned
            remaining_power -= assigned

        return dispatch_plan
    
    def __repr__(self):
        """
        優先級控制器字符串表示
        
        返回:
            str: 控制器信息的簡潔表示
        """
        return u'PriorityController(strategy=%s)' % self.strategy_name


class PSOController(BaseController):
    """
    PSO 優化控制器 (預留實現)
    ============================================
    功能: 使用粒子群優化算法進行功率分配
    
    優化目標:
        - 最小化充電成本
        - 最小化系統損耗
        - 最小化電壓偏差
    """
    
    def __init__(self, charging_station, num_particles=20, num_iterations=50):
        """
        初始化 PSO 控制器
        
        參數:
            charging_station (ChargingStation): 要控制的充電站對象
            num_particles (int): 粒子群大小
            num_iterations (int): 迭代次數
        """
        super(PSOController, self).__init__(
            charging_station,
            strategy_name='pso'
        )
        self.num_particles = num_particles
        self.num_iterations = num_iterations
        self.pso_history = []
    
    def calculate_dispatch(self, current_time, event_manager=None):
        """
        計算 PSO 優化分配方案
        
        參數:
            current_time (float): 當前時間
            event_manager (EventManager): 事件管理器
        
        返回:
            dict: 分配方案
        """
        active_evs = self.charging_station.get_active_evs(current_time)
        if not active_evs:
            return {}

        available_power = self.charging_station.available_power
        max_powers = [
            min(ev.max_charging_power, self._estimate_needed_power(ev))
            for ev in active_evs
        ]

        if sum(max_powers) <= 0.0:
            return {}

        # 粒子群優化初始粒子
        particles = []
        velocities = []
        personal_best = []
        personal_best_scores = []

        for i in range(self.num_particles):
            position = [random.random() * max_p for max_p in max_powers]
            position = self._normalize_allocations(position, max_powers, available_power)
            velocity = [random.uniform(-max_p, max_p) * 0.1 for max_p in max_powers]
            particles.append(position)
            velocities.append(velocity)
            personal_best.append(position[:])
            personal_best_scores.append(self._pso_objective(position, active_evs, current_time))

        global_best = personal_best[0][:]
        global_best_score = personal_best_scores[0]
        for idx, score in enumerate(personal_best_scores):
            if score < global_best_score:
                global_best_score = score
                global_best = personal_best[idx][:]

        for iteration in range(self.num_iterations):
            for idx in range(self.num_particles):
                particle = particles[idx]
                velocity = velocities[idx]
                for dim in range(len(active_evs)):
                    r1 = random.random()
                    r2 = random.random()
                    velocity[dim] = (
                        0.5 * velocity[dim]
                        + 1.0 * r1 * (personal_best[idx][dim] - particle[dim])
                        + 1.0 * r2 * (global_best[dim] - particle[dim])
                    )
                    particle[dim] += velocity[dim]

                particle = self._normalize_allocations(particle, max_powers, available_power)
                particles[idx] = particle

                score = self._pso_objective(particle, active_evs, current_time)
                if score < personal_best_scores[idx]:
                    personal_best_scores[idx] = score
                    personal_best[idx] = particle[:]

                if score < global_best_score:
                    global_best_score = score
                    global_best = particle[:]

        return {
            ev.id: global_best[idx]
            for idx, ev in enumerate(active_evs)
        }

    def _pso_objective(self, allocation, active_evs, current_time):
        """
        PSO 目標函數，優先分配緊急且未充滿的 EV
        """
        score = 0.0
        for idx, ev in enumerate(active_evs):
            assigned = allocation[idx]
            remaining_energy = ev.get_remaining_energy()
            charged_energy = assigned * config.TIME_STEP * config.CHARGING_EFFICIENCY
            remaining_after = max(0.0, remaining_energy - charged_energy)

            time_left = max(ev.departure_time - current_time, config.TIME_STEP)
            urgency = 1.0 + max(0.0, (2.0 - time_left))
            score += (remaining_after * urgency) ** 2

        total_assigned = sum(allocation)
        score += 0.1 * max(0.0, self.charging_station.available_power - total_assigned)
        return score
    
    def __repr__(self):
        """
        PSO 控制器字符串表示
        
        返回:
            str: 控制器信息的簡潔表示
        """
        return u'PSOController(strategy=%s, particles=%d)' % \
               (self.strategy_name, self.num_particles)


class MPCController(BaseController):
    """
    MPC (模型預測控制) 控制器 (預留實現)
    ============================================
    功能: 使用模型預測控制進行功率分配
    
    特點:
        - 考慮未來時間步的狀態
        - 能夠應對預測的事件
    """
    
    def __init__(self, charging_station, prediction_horizon=3):
        """
        初始化 MPC 控制器
        
        參數:
            charging_station (ChargingStation): 要控制的充電站對象
            prediction_horizon (int): 預測時域 (時間步)
        """
        super(MPCController, self).__init__(
            charging_station,
            strategy_name='mpc'
        )
        self.prediction_horizon = prediction_horizon
    
    def calculate_dispatch(self, current_time, event_manager=None):
        """
        計算 MPC 分配方案
        
        參數:
            current_time (float): 當前時間
            event_manager (EventManager): 事件管理器
        
        返回:
            dict: 分配方案
        """
        active_evs = self.charging_station.get_active_evs(current_time)
        if not active_evs:
            return {}

        available_power = self.charging_station.available_power
        required_powers = []
        urgency_weights = []

        for ev in active_evs:
            required = self._estimate_needed_power(ev)
            time_left = max(ev.departure_time - current_time, config.TIME_STEP)
            urgency = 1.0
            if time_left <= self.prediction_horizon:
                urgency = 1.5
            elif time_left <= self.prediction_horizon * 2:
                urgency = 1.2
            required_powers.append(required)
            urgency_weights.append(required * urgency)

        total_required = sum(required_powers)
        if total_required <= available_power:
            return {
                ev.id: required_powers[idx]
                for idx, ev in enumerate(active_evs)
            }

        normalized = self._normalize_allocations(urgency_weights, required_powers, available_power)
        return {
            ev.id: normalized[idx]
            for idx, ev in enumerate(active_evs)
        }
    
    def __repr__(self):
        """
        MPC 控制器字符串表示
        
        返回:
            str: 控制器信息的簡潔表示
        """
        return u'MPCController(strategy=%s, horizon=%d)' % \
               (self.strategy_name, self.prediction_horizon)


class RLController(BaseController):
    """
    強化學習 (RL) 控制器 (預留實現)
    ============================================
    功能: 使用強化學習算法進行自適應功率分配
    
    特點:
        - 能夠從經驗中學習
        - 自適應於系統變化
    """
    
    def __init__(self, charging_station, learning_rate=0.01):
        """
        初始化 RL 控制器
        
        參數:
            charging_station (ChargingStation): 要控制的充電站對象
            learning_rate (float): 學習率
        """
        super(RLController, self).__init__(
            charging_station,
            strategy_name='rl'
        )
        self.learning_rate = learning_rate
        self.q_table = {}  # Q-learning 表
    
    def calculate_dispatch(self, current_time, event_manager=None):
        """
        計算 RL 分配方案
        
        參數:
            current_time (float): 當前時間
            event_manager (EventManager): 事件管理器
        
        返回:
            dict: 分配方案
        """
        active_evs = self.charging_station.get_active_evs(current_time)
        if not active_evs:
            return {}

        state = self._get_state(active_evs)
        if state not in self.q_table:
            self.q_table[state] = {
                'equal': 0.0,
                'priority': 0.0,
                'urgent': 0.0
            }

        epsilon = 0.2
        if random.random() < epsilon:
            action = random.choice(['equal', 'priority', 'urgent'])
        else:
            action = max(self.q_table[state].items(), key=lambda item: item[1])[0]

        dispatch_plan = self._build_dispatch_by_action(action, active_evs, current_time)
        reward = self._calculate_rl_reward(active_evs, dispatch_plan)
        self._update_q_value(state, action, reward)

        return dispatch_plan

    def _get_state(self, active_evs):
        total_soc = sum(ev.soc for ev in active_evs)
        avg_soc = total_soc / len(active_evs)
        return (len(active_evs), int(avg_soc * 10))

    def _build_dispatch_by_action(self, action, active_evs, current_time):
        if action == 'priority':
            sorted_evs = sorted(
                active_evs,
                key=lambda ev: self.calculate_priority(ev, current_time),
                reverse=True
            )
            return self._build_sequential_plan(sorted_evs)
        elif action == 'urgent':
            sorted_evs = sorted(
                active_evs,
                key=lambda ev: ev.departure_time
            )
            return self._build_sequential_plan(sorted_evs)
        else:
            power_per_ev = self.charging_station.available_power / len(active_evs)
            return {
                ev.id: min(power_per_ev, self._estimate_needed_power(ev))
                for ev in active_evs
            }

    def _build_sequential_plan(self, sorted_evs):
        remaining_power = self.charging_station.available_power
        dispatch_plan = {}
        for ev in sorted_evs:
            required = self._estimate_needed_power(ev)
            if required <= 0.0 or remaining_power <= 0.0:
                dispatch_plan[ev.id] = 0.0
                continue
            assigned = min(required, remaining_power)
            if assigned < ev.min_charging_power:
                assigned = 0.0
            dispatch_plan[ev.id] = assigned
            remaining_power -= assigned
        return dispatch_plan

    def _calculate_rl_reward(self, active_evs, dispatch_plan):
        remaining = 0.0
        for ev in active_evs:
            assigned = dispatch_plan.get(ev.id, 0.0)
            remaining_energy = ev.get_remaining_energy()
            charged = assigned * config.TIME_STEP * config.CHARGING_EFFICIENCY
            remaining += max(0.0, remaining_energy - charged)
        return -remaining

    def _update_q_value(self, state, action, reward):
        old_value = self.q_table[state].get(action, 0.0)
        self.q_table[state][action] = old_value + self.learning_rate * (reward - old_value)
    
    def __repr__(self):
        """
        RL 控制器字符串表示
        
        返回:
            str: 控制器信息的簡潔表示
        """
        return u'RLController(strategy=%s, lr=%.4f)' % \
               (self.strategy_name, self.learning_rate)


def create_controller(charging_station, strategy_name='equal_sharing', **kwargs):
    """
    控制器工廠函數
    
    功能: 根據策略名稱創建相應的控制器
    
    參數:
        charging_station (ChargingStation): 充電站對象
        strategy_name (str): 策略名稱
        **kwargs: 其他參數
    
    返回:
        BaseController: 對應的控制器對象
    
    示例:
        controller = create_controller(station, 'equal_sharing')
        controller = create_controller(station, 'pso', num_particles=30)
    """
    if strategy_name == 'equal_sharing':
        return EqualSharingController(charging_station)
    elif strategy_name == 'priority':
        return PriorityController(charging_station)
    elif strategy_name == 'pso':
        num_particles = kwargs.get('num_particles', 20)
        num_iterations = kwargs.get('num_iterations', 50)
        return PSOController(charging_station, num_particles, num_iterations)
    elif strategy_name == 'mpc':
        prediction_horizon = kwargs.get('prediction_horizon', 3)
        return MPCController(charging_station, prediction_horizon)
    elif strategy_name == 'rl':
        learning_rate = kwargs.get('learning_rate', 0.01)
        return RLController(charging_station, learning_rate)
    else:
        # 默認返回平均分配控制器
        return EqualSharingController(charging_station)
