# 투과 측정용 DIY 3D 프린팅 적분구 설계 최적화 — Monte Carlo 광선 추적
전산물리학 2026 Final Project · 김나연 (2330003)

발표 자료: `ComputationalPhysics_Final.pptx` · 코드 보고서: `ComputationalPhysics_Final_Report.pdf`

## 코드 (모두 같은 폴더에 두고 실행, Python 3.12 · numpy · matplotlib)
| 순서 | 파일 | 내용 | 시간 |
|---|---|---|---|
| Step 1 | `q1_theory.py` | 이상적인 구 이론식 η(ρ) (급수 합 = 닫힌 식) | 즉시 |
| | `mc_algorithm.py` | Ideal-Sphere MC (광자 하나씩 / 배열 run_fast), 이론식과 비교 | ~1분 |
| | `q1_theory_develop.py` | 평가 1(이론 vs MC), 평가 2(세 기준 → ρ ≥ 0.964) | 3~5분 |
| Step 2 | `mc_algorithm_consider_shape.py` | Real-Sphere MC (포트 깊이 L, Baffle h, 파이버, 남은 빛 + NEE) | ~1분 |
| | `q2_check_geometry.py` / `_figs.py` | 검증: 광자 보존, NEE = 실제 도착, 포트 벽 · Baffle 처음 닿는 몫 | ~1분 |
| | `q2_nee_pinhole.py` | 검증: 핀홀 크기별 광자 개수 세기 vs NEE | ~1분 |
| | `q2_geometry.py` | 형상 스캔 A~D → `q2_results.json` (`--plot` 으로 그림만 다시) | ~10분 |
| 그림 | `slide_figs_redraw.py`, `slide_firsthit_schematic.py`, `slide11_ideal_vs_real.py`, `report_new_figs.py` | 발표 · 보고서용 모식도 | 즉시 |

각 파일 머리의 `# [AI 활용]` 주석에 Claude(Anthropic)에게 무엇을 요청해 어떤 코드를 받았는지 적어 두었습니다.

## 새 설계 v2 (`적분구_v2_FDM/`)
시뮬레이션 결과(포트 깊이 L ≤ 4.7 mm, 아래 Baffle ≈ 8 mm)로 다시 설계한 STL과 조립 · 출력 안내.
MC 예측: 산란 오차 ε −21.3 % → +0.2 %, 신호 72 %, 섞임 8.4 %.
