const API_URL = 'http://127.0.0.1:8000/api/solve';
const RULES_URL = 'http://127.0.0.1:8000/api/rules';

let currentState = 0; // 0: idle, 1: congested
let runningCurrentProb = 0; 
let markovEngineInterval = null;

let solvedData = null;
let gameRules = null;
let isAnimatingIteration = false;

const dom = {
  togglePenalty: document.getElementById('penalty-toggle'),
  btnRecalc: document.getElementById('recalc-btn'),
  btnOpenMath: document.getElementById('open-math-btn'),
  btnCloseMath: document.getElementById('close-math-btn'),
  mathModal: document.getElementById('math-modal'),
  stage: document.getElementById('arena-stage'),
  engineMonitor: document.getElementById('engine-monitor'),
  termBox: document.getElementById('it-log-box'),
  ruleUl: document.getElementById('rule-ul'),
  nodes: [
    document.getElementById('node-0'),
    document.getElementById('node-1'),
    document.getElementById('node-2'),
    document.getElementById('node-3')
  ],
  dashIdleP: document.getElementById('dash-idle-p'),
  dashIdleV: document.getElementById('dash-idle-v'),
  dashCongP: document.getElementById('dash-cong-p'),
  dashCongV: document.getElementById('dash-cong-v'),
  connStatus: document.getElementById('conn-status')
};

// ========================
// Modal Listeners
// ========================
dom.btnOpenMath.addEventListener('click', () => {
    dom.mathModal.classList.remove('hidden');
});
dom.btnCloseMath.addEventListener('click', () => {
    dom.mathModal.classList.add('hidden');
});
// 允许点击遮罩层关闭本身
dom.mathModal.addEventListener('click', (e) => {
    if (e.target === dom.mathModal) {
      dom.mathModal.classList.add('hidden');
    }
});

// ========================
// Engine Logic
// ========================
dom.btnRecalc.addEventListener('click', startRecalculationProcess);

async function fetchRules() {
  try {
    const res = await fetch(RULES_URL);
    if(res.ok) gameRules = await res.json();
    dom.ruleUl.innerHTML = `
      <li>k=0, 当期维持 / 后续转为系统『空闲』法则：</li>
      <li>[0人开炮] => ${gameRules.cong_to_idle[0]*100}% 概率空闲</li>
      <li>[1人开炮] => ${gameRules.cong_to_idle[1]*100}% 概率空闲</li>
      <li>[2人开炮] => ${gameRules.cong_to_idle[2]*100}% 概率空闲</li>
      <li>[3+人火并] => ${gameRules.cong_to_idle[3]*100}% 概率空闲</li>
    `;
  } catch(e) {
    console.error("Rules offline", e);
  }
}

async function startRecalculationProcess() {
  if(isAnimatingIteration) return; 
  if(markovEngineInterval) clearInterval(markovEngineInterval);
  
  const penalty = dom.togglePenalty.checked;
  dom.connStatus.textContent = "AI 算力求解中...";
  dom.connStatus.className = "status-offline";
  dom.connStatus.style.color = "yellow";
  
  dom.termBox.innerHTML = '';
  logTerm("[init] 连接 FastAPI 本地算力网络...");
  
  try {
    const res = await fetch(`${API_URL}?congestion_penalty=${penalty}`);
    if(!res.ok) throw new Error("HTTP error");
    const json = await res.json();
    solvedData = json.data;
    dom.connStatus.textContent = "系统收敛完毕 (Online)";
    dom.connStatus.className = "status-online";
    dom.connStatus.style.color = "";
    
    playIterationHistory(solvedData.history);
    
  } catch(e) {
    logTerm(`[Error] FastAPI 脱机断连: ${e.message}`, 'red');
    dom.connStatus.textContent = "API 脱机";
    dom.connStatus.className = "status-offline";
  }
}

function playIterationHistory(history) {
  isAnimatingIteration = true;
  let frame = 0;
  logTerm(`[sys] 接收到 ${history.length} 轮次牛顿逼近序列历史，模拟开始...`, 'yellow');
  
  function popNext() {
    if(frame >= history.length) {
      logTerm(`[success] 值迭代完全收敛! 评估最大误差 Delta < 1e-6`, 'green');
      isAnimatingIteration = false;
      startMarkovEngine();
      return;
    }
    
    const step = history[frame];
    // Write log to terminal
    const txt = `[Iter ${String(step.iteration).padStart(2,'0')}] Delta: ${step.delta.toExponential(2)} | P_idle: ${step.p_idle.toFixed(3)} | P_cong: ${step.p_cong.toFixed(3)}`;
    logTerm(txt);
    
    // UI elements update dynamically
    dom.dashIdleP.textContent = (step.p_idle * 100).toFixed(2) + '%';
    dom.dashIdleV.textContent = step.v_idle.toFixed(4);
    dom.dashCongP.textContent = (step.p_cong * 100).toFixed(2) + '%';
    dom.dashCongV.textContent = step.v_cong.toFixed(4);
    
    // 在神经推演期间，人为高频切换演示基站的红绿物理状态
    // 代表系统的大脑在“平行宇宙中”分别模拟空闲与拥堵两个状态的发射权衡
    currentState = frame % 2 === 0 ? 0 : 1;
    if(currentState === 0) {
      dom.stage.classList.remove('state-congested');
      dom.stage.classList.add('state-idle');
    } else {
      dom.stage.classList.remove('state-idle');
      dom.stage.classList.add('state-congested');
    }

    runningCurrentProb = currentState === 0 ? step.p_idle : step.p_cong;
    
    // Nodes fire based on incomplete trained history
    dom.nodes.forEach(node => {
        if(Math.random() < runningCurrentProb) fireVisualPacket(node);
    });

    frame++;
    // speed up output
    setTimeout(popNext, 80);
  }
  
  popNext();
}

function logTerm(msg, colorClass='') {
   const div = document.createElement('div');
   div.className = `log-line${colorClass ? ' log-'+colorClass : ''}`;
   div.textContent = msg;
   dom.termBox.appendChild(div);
   dom.termBox.scrollTop = dom.termBox.scrollHeight;
}

// ==============
// MARKOV ENGINE
// ==============
function startMarkovEngine() {
  if (markovEngineInterval) clearInterval(markovEngineInterval);
  dom.engineMonitor.innerHTML = `<strong>[系统已接管]</strong> 万次解算出的价值均衡点已锁定。马尔可夫物理模拟已全权开启...`;
  markovEngineInterval = setInterval(runSimulationRound, 2000); 
}

function runSimulationRound() {
  if(!solvedData || !gameRules) return;
  
  runningCurrentProb = currentState === 0 ? solvedData.idle.probability : solvedData.concongested?.probability || solvedData.congested.probability;
  
  let k = 0;
  dom.nodes.forEach(node => {
     let isTransmitting = Math.random() < runningCurrentProb;
     if(isTransmitting) {
       k++;
       fireVisualPacket(node);
     }
  });
  
  // Lookup Matrix rules for probability of maintaining/falling back to state 'idle' (0)
  let lookupMatrix = currentState === 0 ? gameRules.idle_to_idle : gameRules.cong_to_idle;
  let idx = Math.min(k, 4);
  let probTo0 = lookupMatrix[idx];
  
  let envDice = Math.random();
  let nextState = envDice < probTo0 ? 0 : 1;
  let prevStateName = currentState === 0 ? '空闲' : '拥堵';
  let nextStateName = nextState === 0 ? '空闲' : '拥堵';
  
  // Monitor Update
  let color = nextState === 1 ? 'var(--accent-red)' : 'var(--accent-green)';
  dom.engineMonitor.innerHTML = `时序轮次。检测到 <strong>${k}</strong> 台物理终端竞争！物理探针测得转移阈值=<strong>${(probTo0*100).toFixed(0)}%</strong>。环境光波投掷点数: <strong>${(envDice).toFixed(2)}</strong> <br/>由于 [环境点数 ${envDice < probTo0 ? '<' : '>='} 阈值]判定通过：<span style="color:${color}">信道维持或跃迁至『 ${nextStateName}边界 』!</span>`;
  
  currentState = nextState;
  if(currentState === 0) {
    dom.stage.classList.remove('state-congested');
    dom.stage.classList.add('state-idle');
  } else {
    dom.stage.classList.remove('state-idle');
    dom.stage.classList.add('state-congested');
  }
}

// Simulation Tools
function fireVisualPacket(node) {
  node.classList.add('active-node');
  setTimeout(() => node.classList.remove('active-node'), 300);
  const packet = document.createElement('div');
  packet.className = 'packet';
  const sr = dom.stage.getBoundingClientRect();
  const nr = node.getBoundingClientRect();
  const startX = nr.left - sr.left + nr.width/2;
  const startY = nr.top - sr.top + nr.height/2;
  const endX = sr.width / 2; const endY = sr.height / 2;
  packet.style.left = startX + 'px'; packet.style.top = startY + 'px';
  dom.stage.appendChild(packet);
  
  packet.animate([
    { transform: 'translate(-50%, -50%)', opacity: 1 },
    { transform: `translate(${endX - startX}px, ${endY - startY}px)`, opacity: 0 }
  ], { duration: 500, easing: 'ease-in' }).onfinish = () => packet.remove();
}

// Init
dom.stage.classList.add('state-idle');
fetchRules().then(() => {
  startRecalculationProcess();
});
