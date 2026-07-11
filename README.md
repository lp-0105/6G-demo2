# IoT Stochastic Game Channel Access Demo

## Second Assignment

### Paper Title

Non-Cooperative Stochastic Game for IoT Wireless Channel Access Based on Value Iteration with Visualization Implementation

### Project Overview

This project models a four-node IoT wireless channel access problem as a two-state non-cooperative stochastic game. The solver computes symmetric mixed-strategy equilibrium transmission probabilities for idle and congested channel states by value iteration. A FastAPI backend exposes the numerical results, and a Vite frontend visualizes convergence and Markov state transitions.

### Algorithm

Run the solver directly:

```powershell
python solver.py
```

Install Python dependencies if needed:

```powershell
pip install -r requirements.txt
```

### Backend

Start the FastAPI service:

```powershell
python api.py
```

The default API base URL is:

```text
http://127.0.0.1:8000
```

Useful endpoints:

```text
http://127.0.0.1:8000/api/solve
http://127.0.0.1:8000/api/rules
```

### Frontend

Install frontend dependencies and start the Vite dev server:

```powershell
cd frontend
npm install
npm run dev
```

The frontend expects the backend at `http://127.0.0.1:8000`.

### LaTeX Compilation

Compile the revised paper from the project root:

```powershell
pdflatex paper_revised.tex
pdflatex paper_revised.tex
```

The revised PDF is:

```text
paper_revised.pdf
```

### GitHub Submission

Suggested commands after checking the generated files:

```powershell
git add .
git commit -m "Revise second assignment paper and references"
git push origin main
```
