from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import numpy as np
from solver import IoTStochasticGame

app = FastAPI(title="IoT Stochastic Game API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class TracedIoTGame(IoTStochasticGame):
    """
    为了前后端可视化演示，专门扩展原来项目里的核心类，
    以便抓取这几百次寻找最优化策略途中的数学推演快照。
    """
    def solve_traced(self, max_iter=1000, tol=1e-6):
        history = []
        P_eq = np.zeros(len(self.states))
        
        for iteration in range(max_iter):
            V_next = np.zeros(len(self.states))
            for s in self.states:
                p_s = self._find_equilibrium_p(s)
                P_eq[s] = p_s
                V_next[s] = self.compute_q_value(s, 'W', p_s)
                
            delta = np.max(np.abs(V_next - self.V))
            history.append({
                "iteration": iteration + 1,
                "delta": float(delta),
                "v_idle": float(V_next[0]),
                "v_cong": float(V_next[1]),
                "p_idle": float(P_eq[0]),
                "p_cong": float(P_eq[1])
            })
            
            if delta < tol:
                self.V = V_next
                break
            self.V = V_next
            
        return P_eq, self.V, history

@app.get("/api/solve")
def get_solution(congestion_penalty: bool = True):
    game = TracedIoTGame(congestion_penalty=congestion_penalty)
    p_eq, v_eq, history = game.solve_traced()
    
    return {
        "status": "success",
        "data": {
            "idle": {
                "probability": float(p_eq[0]),
                "state_value": float(v_eq[0])
            },
            "congested": {
                "probability": float(p_eq[1]),
                "state_value": float(v_eq[1])
            },
            "history": history
        }
    }

@app.get("/api/rules")
def get_rules():
    """抛出在 backend 原本隐藏的转移概率法则给前端展示使用"""
    return {
        "idle_to_idle": [1.0, 0.9, 0.4, 0.1, 0.05],
        "cong_to_idle": [0.9, 0.6, 0.2, 0.1, 0.05]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api:app", host="127.0.0.1", port=8000, reload=True)
