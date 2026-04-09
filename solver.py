import numpy as np
from scipy.stats import binom
from scipy.optimize import brentq
import sys

class IoTStochasticGame:
    """
    四人随机博弈模型求解框架，求解IoT设备竞争无线信道的混合策略纳什均衡（通过值迭代）。
    信道拥有两个状态：0=空闲 (Idle), 1=拥堵 (Congested)。
    """
    def __init__(self, 
                 num_devices=4, 
                 gamma=0.9, 
                 r_success=10, 
                 r_collision=-5, 
                 c_tx=-1, 
                 congestion_penalty=True):
        self.N = num_devices              # 设备总数
        self.gamma = gamma                # 折扣因子
        self.r_success = r_success        # 发送成功奖励
        self.r_collision = r_collision    # 碰撞惩罚
        self.c_tx = c_tx                  # 发送成本
        self.congestion_penalty = congestion_penalty # 是否在拥堵时施加等待惩罚
        
        # 状态空间和初始值函数 V(s)
        self.states = [0, 1]              
        self.V = np.zeros(len(self.states))
        
    def _get_transition_prob(self, s, k):
        """
        计算状态转移概率 P(s'|s, k)
        s: 当前状态 (0 或 1)
        k: 本轮总共发送设备的数量
        """
        # 防止越界，限制 k 索引范围在 0 到 4 之间
        k_idx = int(min(k, 4))
        
        if s == 0:
            # 状态0(空闲): 转移到 0 (维持空闲) 的五阶概率
            probs = [1.0, 0.9, 0.4, 0.1, 0.05]
            p_to_0 = probs[k_idx]
        elif s == 1:
            # 状态1(拥堵): 转移到 0 (恢复空闲) 的五阶概率
            probs = [0.9, 0.6, 0.2, 0.1, 0.05]
            p_to_0 = probs[k_idx]
        else:
            raise ValueError("未知的状态")
            
        return np.array([p_to_0, 1.0 - p_to_0])
        
    def _compute_immediate_reward(self, s, action, k):
        """
        计算即时收益
        """
        if action == 'T':  # 传输 (Transmit)
            return self.c_tx + (self.r_success if k == 1 else self.r_collision)
        else:              # 等待 (Wait)
            # 在拥堵状态下，开启等待延迟惩罚可以打破概率对称性
            if self.congestion_penalty and s == 1:
                return -1.0
            return 0.0

    def compute_q_value(self, s, action, p_others):
        """
        计算 Q(s, action, p_others) 期望值
        """
        rv = binom(self.N - 1, p_others)
        q_expected = 0.0
        
        for k_others in range(self.N):
            prob = rv.pmf(k_others)
            if prob < 1e-12: 
                continue
                
            # 加上自己的行动才能得出当前轮所有的发射数量 k
            k = k_others + 1 if action == 'T' else k_others
            
            # 即时收益
            imm_r = self._compute_immediate_reward(s, action, k)
            
            # 状态转移
            trans_prob = self._get_transition_prob(s, k)
            
            # 累加贝尔曼方程右侧
            q_expected += prob * (imm_r + self.gamma * np.dot(trans_prob, self.V))
            
        return q_expected
        
    def _find_equilibrium_p(self, s):
        """
        求解给定状态 s 的混合策略均衡概率 p*
        目标是让 Q(s, 'T', p) - Q(s, 'W', p) = 0
        """
        def q_diff(p):
            return self.compute_q_value(s, 'T', p) - self.compute_q_value(s, 'W', p)
            
        try:
            # 使用 brentq 在 [0, 1] 间寻找使得差值为 0 的概率
            p_star = brentq(q_diff, 0.0, 1.0)
        except ValueError:
            # 找不到使得差值的正负反转的区间，说明解在边界上：
            # 若任意别人传输的概率下，传输收益都比等待低：
            if q_diff(0.0) <= 0:
                p_star = 0.0
            # 若怎么都是传输好：
            elif q_diff(1.0) >= 0:
                p_star = 1.0
            else:
                p_star = 0.0
                
        return p_star

    def solve(self, max_iter=1000, tol=1e-6, verbose=True):
        """
        执行值迭代，直至值函数收敛
        """
        print(f"开始值迭代... (开启拥堵延迟惩罚: {self.congestion_penalty})")
        P_eq = np.zeros(len(self.states))
        
        for iteration in range(max_iter):
            V_next = np.zeros(len(self.states))
            
            for s in self.states:
                # 找到该阶段的最优均衡传输概率 P(Transmit)
                p_s = self._find_equilibrium_p(s)
                P_eq[s] = p_s
                
                # 对称博弈的价值由自身的均衡策略价值决定，这里取“等待”这一策略时的价值也可，因为期望价值在混合策略里是均等的
                V_next[s] = self.compute_q_value(s, 'W', p_s)
                
            # 判定收敛
            delta = np.max(np.abs(V_next - self.V))
            
            # 白盒化：每 5 次迭代打印一次追踪状态
            if verbose and (iteration % 5 == 0):
                print(f"   [第 {iteration:3d} 次迭代] 误差 delta={delta:.2e} | V(0)={V_next[0]:.4f}, V(1)={V_next[1]:.4f} | P_tx(0)={P_eq[0]:.4f}, P_tx(1)={P_eq[1]:.4f}")
                
            if delta < tol:
                print(f"  -> 在第 {iteration + 1} 次迭代后收敛。 最大误差判定为: {delta:.2e}")
                self.V = V_next
                
                # 白盒化：收敛时打印纳什均衡点的最终 Q 值证明等式成立
                if verbose:
                    print(f"  -> [解析收敛点Q值验证]")
                    for s in self.states:
                        q_t = self.compute_q_value(s, 'T', P_eq[s])
                        q_w = self.compute_q_value(s, 'W', P_eq[s])
                        print(f"     状态 {s} 均衡时：期望收益 Q(发送) = {q_t:.4f}  ==  Q(等待) = {q_w:.4f}")
                        
                break
                
            self.V = V_next
            
        return P_eq, self.V

if __name__ == "__main__":
    # 使用面向对象的类进行模型实例化求解
    print("-" * 60)
    print("【测试场景一：不惩罚拥堵状态的严格初始模型】")
    game_strict = IoTStochasticGame(congestion_penalty=False)
    p_orig, v_orig = game_strict.solve()
    print(f" 状态 0 (空闲):        P_tx = {p_orig[0]:.4f}, State_Value V(0) = {v_orig[0]:.4f}")
    print(f" 状态 1 (拥堵):        P_tx = {p_orig[1]:.4f}, State_Value V(1) = {v_orig[1]:.4f}")
    
    print("-" * 60)
    print("【测试场景二：业务优化模型 —— 为打破无差异性并符合物理实际，在拥堵时施加等待惩罚】")
    game_optimized = IoTStochasticGame(congestion_penalty=True)
    p_mod, v_mod = game_optimized.solve()
    print(f" 状态 0 (空闲):        P_tx = {p_mod[0]:.4f}, State_Value V(0) = {v_mod[0]:.4f}")
    print(f" 状态 1 (拥堵):        P_tx = {p_mod[1]:.4f}, State_Value V(1) = {v_mod[1]:.4f}")
    print("-" * 60)
