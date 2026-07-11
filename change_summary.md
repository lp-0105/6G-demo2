# Change Summary

## Files Created or Updated

- Created `paper_revised.tex` from `paper_original.tex` and revised only the new file.
- Created `paper_revised.pdf` after LaTeX compilation.
- Created `reference_audit.md`.
- Created `reference_todo.md` for unresolved reference-completeness items.
- Created `change_summary.md`.
- Created `README.md`.
- Created `.gitignore`.
- Updated `requirements.txt` to include backend dependencies `fastapi` and `uvicorn`.

## Main Text Changes

- Replaced the unsupported `keywords` environment with an article-compatible `\noindent\textbf{Keywords:}` line.
- Rewrote the abstract to avoid claims such as "innovative" and universal IoT applicability.
- Added a concise related-work paragraph in the Introduction covering ALOHA, wireless game theory, mean-field games, cooperative games, deep reinforcement learning, and evolutionary games.
- Clarified that transition probabilities are manually set simulation parameters.
- Clarified that the reward values and congested-state waiting penalty are course-experiment design choices.
- Replaced strong claims such as "fundamentally avoided system deadlock", "strictly satisfies", "low computational complexity", and "suitable for lightweight IoT terminals" with cautious statements tied to the current small-scale model.
- Added an explicit interpretation of the phenomenon `p_1^*=0.2910 > p_0^*=0.2496`: the penalty makes the equilibrium state-dependent, but congestion reduction would require additional throughput, collision-rate, delay, and state-occupancy metrics.

## Reference Changes

- Added and cited:
  - `li2021noma_mec_mfg`
  - `liang2018cooperative`
  - `yang2018dynamic`
- Removed from the revised bibliography:
  - `shi2020game`, because the original title/author/journal/year/page combination could not be verified.
- Corrected:
  - Roberts ALOHA page range from `28--2` to `28--42`.
  - Nash paper DOI added as `10.1073/pnas.36.1.48`.

## Solver Verification

Command used:

```powershell
python solver.py
```

Additional precision check used the existing `IoTStochasticGame` class without modifying `solver.py`.

| Group | `p_0^*` | `p_1^*` | Iterations | Final residual | `Q(0,T)-Q(0,W)` | `Q(1,T)-Q(1,W)` |
|---|---:|---:|---:|---:|---:|---:|
| No-penalty control | 0.2631937003 | 0.2631937003 | 1 | 0.000000000000e+00 | -6.698808174832e-14 | -6.698808174832e-14 |
| Waiting-penalty model | 0.2495857498 | 0.2910353130 | 117 | 9.034372827621e-07 | -1.125544102365e-12 | -9.254819133275e-13 |

No throughput, collision rate, delay, or percentage improvement was added because the program does not compute those metrics.
