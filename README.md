# Dobby · Robotics Control & Learning Research Harness

로봇 **제어와 학습을 함께 연구하는 팀**을 위한 멀티에이전트 하네스입니다. 학습한 dynamics나 residual model을 feedforward, DOB, MPC에 연결하거나 learned policy를 closed loop에서 평가할 때, 누가 무엇을 바꿀 수 있는지와 다음 단계에 어떤 근거를 넘겨야 하는지를 정합니다.

예를 들어 *같은 데이터 수집 예산으로 학습한 토크 모델을 교체했을 때, 고정된 controller가 미학습 payload에서도 더 잘 추종하는가?*라는 질문에는 모델 평가와 폐루프 평가가 모두 필요합니다. Dobby는 두 평가를 같은 실험 계획으로 관리하고, 최종 그래프의 수치를 해당 trial까지 추적할 수 있게 합니다.

## 운영 흐름

```mermaid
flowchart TD
    question["연구자 · 질문과 비교 조건 확정"]
    scope["통합 담당 · 역할, 변경 범위, 인계 기준"]
    model["학습 · 데이터 split과 모델 평가"]
    runtime["통합 · export와 runtime 출력 대조"]
    closed["제어 · 병렬 시뮬레이션과 실로봇 평가"]
    check{"독립 검산 · 비교 조건과 지표"}
    figure["도표와 원고 · 근거와 주장 연결"]
    revise["차이가 시작된 단계 수정"]
    question --> scope --> model --> runtime --> closed --> check
    check -->|일치| figure
    check -->|차이 발견| revise
    revise -.-> check
```

**운영 지도**에서 단계를 누르면 담당 역할, 남길 산출물, 다음 단계의 통과 조건을 확인할 수 있습니다. HTML 파일을 내려받아 브라우저에서 여세요. [인터랙티브 운영 지도](harness-map.html)

<details>
<summary>규칙을 바꾸면 어디에 기록하나요?</summary>

연구자가 비교 기준을 바꾼 이유와 적용 버전을 결정 기록에 남깁니다. 팀 공통 기준은 `AGENTS.md`에, 반복 가능한 절차는 작업별 지침과 검사 코드에 반영합니다. 다음 실험에는 적용할 버전과 완료 조건을 명시합니다.

</details>

<details>
<summary>멀티코어 실행을 멈췄다가 어떻게 이어 가나요?</summary>

dispatcher가 새 trial 배정을 멈추고 작업 ID별 상태를 기록합니다. 재개 시 코드·설정·모델의 버전과 완료 로그를 대조하고, 완전한 결과는 재사용하고 미완료 ID만 같은 설정과 seed로 재시도합니다. 결과는 trial ID별로 합칩니다.

</details>

<details>
<summary>분석 담당자와 검토자의 계산이 다르면 어떻게 하나요?</summary>

원신호의 좌표계·단위·시간축부터 대조합니다. 그다음 필터, 평가 구간, 지표와 집계 순서를 확인해 처음 달라진 중간값을 찾습니다. 비교 설계나 전처리에 따라 해석이 달라지면 해당 조건을 논문 문장과 캡션에 함께 기록합니다.

</details>

## Subagent 팀 구성

**통합 담당 1명과 검토 역할 3개**로 시작합니다. 통합 담당은 비교 명세와 원자료 버전을 고정합니다. 다음 검토는 같은 입력으로 병렬 진행할 수 있습니다.

| Subagent | 확인할 질문 | 반환할 근거 |
| --- | --- | --- |
| 데이터·학습 | test 궤적이 학습에 들어갔는가? 데이터 예산과 모델 버전이 일치하는가? | split·학습 기록의 위치, 모델 hash, 확인 범위 |
| Runtime·제어 | 의도한 모델이 controller에 연결됐는가? 비교군의 gain·filter·제한이 설계와 맞는가? | export 대조, 실제 설정과 trial ID, 차이 |
| 원자료·주장 | 같은 구간·단위로 재계산하면 표와 그림이 재현되는가? 어떤 조건에서 결론이 뒤집히는가? | 지표 재계산값, 반례, 원고에서 쓸 수 있는 범위 |

통합 담당은 세 보고서를 받은 뒤 상충하는 판단을 원자료에서 다시 확인하고 공동 파일에 반영합니다. 새 학습이나 export처럼 앞 작업의 산출물이 필요한 단계는 순서대로 인계합니다. [위임 프롬프트, Codex TOML 설정과 통합 절차](SUBAGENTS.md)

## 기존 프로젝트에 적용하기

1. [`AGENTS.template.md`](AGENTS.template.md)를 프로젝트의 `AGENTS.md`에 옮기고, 기존 데이터·학습·export·controller·도표의 진입점을 적습니다. 먼저 **연구 질문 한 줄, 기준 방법, 변경할 블록 하나, 비교 단위**를 채웁니다.
2. **작업별 역할과 출력 경로를 지정합니다.** 학습 담당은 모델과 평가 로그, 제어 담당은 실행 설정과 trial별 원신호, 독립 검토자는 읽기 전용으로 다시 계산한 지표를 반환합니다. 한 사람이 여러 역할을 맡을 때도 실행 기록과 검산 기록을 남깁니다.
3. **한 조건에서 baseline과 후보를 끝까지 비교합니다.** 같은 입력의 export 출력을 대조한 뒤 두 방법을 평가합니다. 계획한 조건으로 확장하기 전에 시뮬레이션 종료, 물리·수치 한계, 저장된 신호에서 지표 한 행 재계산, 그림 한 점 재현까지 확인합니다.
4. **측정한 자원으로 병렬 실행 규모를 정합니다.** worker와 자식 프로세스의 peak RSS, 내부 thread, 사용 가능한 CPU·GPU·라이선스를 확인합니다. worker는 자기 trial 디렉터리에 쓰고, 통합 담당은 고유 ID로 결과를 합칩니다.

MATLAB/Simulink, Python 기반 simulator, ROS 기반 실험 등 기존 도구의 실행·로그 형식에 맞춰 적용할 수 있습니다. [운영 가이드와 기록 양식](RESEARCH_HARNESS.md)

## 예제 · 토크 예측과 추종 성능

가상 로봇의 여섯 평가 조건에서 baseline과 learned model을 같은 조건끼리 짝지었습니다. 토크 예측 RMSE는 공통 입력을 사용한 offline 지표, 추종 RMSE는 각 방법의 closed-loop trial에서 계산한 지표입니다. 그림의 0선 왼쪽은 후보 오차가 낮은 조건입니다.

![가상 로봇 예제. 토크 예측 RMSE는 여섯 조건 중 다섯에서 낮고, 추종 RMSE는 세 조건에서 낮으며 한 조건에서 같고 두 조건에서 높다.](paired_control.png)

가령 **Heavy payload**에서 토크 예측 RMSE는 1.15 Nm 낮고, 추종 RMSE는 1.5 mrad 높습니다. 이처럼 모델 정확도와 제어 성능을 각각 집계하면 평균에 가려진 조건을 찾을 수 있습니다. [가상 데이터 CSV](paired_control_metrics.csv) · [그림 생성 코드](plot_paired_control.py)

저장소를 내려받은 뒤 Matplotlib가 설치된 Python 환경에서 아래 명령을 실행하면 그림과 짝별 요약을 재생성합니다.

```sh
python3 plot_paired_control.py
```

## 라이선스

[MIT License](LICENSE)
