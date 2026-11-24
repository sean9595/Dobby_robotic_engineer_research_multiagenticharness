# 로봇 제어·학습 연구의 Subagent 구성

한 실험을 **통합 담당과 독립 검토 역할**로 시작한다. 예를 들어 학습한 dynamics model을 feedforward에 넣은 비교에서는 데이터·학습, runtime·제어, 원자료·주장에 서로 다른 질문을 맡긴다. 연구 책임자는 비교군·조건·허용 범위를 정하고, 통합 담당은 같은 버전을 배정하고 결과를 합친다.

## 언제 병렬로 보내는가

| 상황 | 배치 방법 |
| --- | --- |
| 데이터, 모델, trial이 이미 저장돼 있다 | 같은 비교 명세를 세 검토자에게 주고, 담당 질문별로 독립 확인시킨다. |
| 새로운 학습 모델을 제어기에 연결한다 | 데이터·학습 → export 대조 → 폐루프 pilot 순으로 인계한다. 각 단계의 입력이 확정된 뒤 관련 검토를 맡긴다. |
| 시뮬레이션이 수백 개다 | 담당자가 실행기를 하나 운영한다. 실행기가 고유 trial ID를 계산 worker에 배정하고, subagent는 실행 목록·로그·지표를 점검한다. |
| 원고가 완성됐다 | 문제·기여·결론의 연결, 식과 runtime 구현의 일치, 실험·Figure의 근거를 서로 다른 검토자에게 맡긴다. 원고 버전과 투고처, 대상 절을 공통으로 지정한다. |

하나의 파일을 수정하는 작업은 통합 담당이 맡거나 한 worker에게 배정한다. 서로 독립적으로 작성할 수 있는 코드는 출력 디렉터리를 나눈다. 검토자 수와 MATLAB/Python의 동시 worker 수는 각 작업의 비용과 자원에 맞춰 정한다.

## 1. 매번 위임할 때 채우는 패킷

```text
역할과 질문        = runtime 검토자 / 두 모델이 실제로 지정된 FF에 연결됐는가?
공통 입력          = 비교 명세, 코드 ref, 모델·export hash, trial 목록
먼저 읽을 근거     = 모델을 로드하는 코드, 실제 설정, raw log의 모델 ID
고정할 조건        = plant·reference·gain·cutoff·sample time·토크 제한
쓰기·실행 범위     = 읽기 및 저장 로그 검산 / 결과는 응답으로 반환
통과 기준          = 예정한 모델 ID와 실제 적용 ID, 공통 제어 설정이 일치
반환 형식          = 상태 / 파일·행 또는 trial ID / 관찰값·재계산식 / 영향 / 남은 확인
```

읽을 파일과 경로는 해당 저장소의 실제 값으로 채운다. 쓸 역할을 줄 때는 담당 경로·허용한 명령과 시도를 적고, 기존 사용자 변경을 보존하며 바꾼 파일과 검증 결과를 반환하게 한다. 모델 버전이나 보호 설정이 서로 다르면 차이가 비교에 미치는 영향을 먼저 기록한다.

## 2. Codex에서 역할을 등록하는 예

로컬 Codex에서 아래 블록을 각각 프로젝트 루트의 `.codex/agents/`에 저장한다. 파일에 둔 지침은 매번 반복할 역할을 정의한다. 비교 명세, 읽을 경로, 허용한 작업처럼 실행마다 바뀌는 값은 위임할 때 함께 전달한다. 별도 기본값이나 실행 시 지정한 값이 없다면 상위 세션의 모델과 reasoning effort를 상속한다. [Codex Subagents 공식 문서](https://developers.openai.com/codex/subagents#custom-agents)

**`.codex/agents/dobby-learning-reviewer.toml`**

```toml
name = "dobby-learning-reviewer"
description = "Audit data splits, training budgets, and learned model provenance."
developer_instructions = """
Compare the agreed acquisition budget, train/validation/test split, preprocessing,
and model hashes with the saved manifests. Check leakage at the trajectory,
payload, or session level specified in the question.
Read the inputs and return findings in the chat. Give evidence paths, row or
trial IDs, the comparison impact, and missing records. Keep project files intact.
"""
```

**`.codex/agents/dobby-control-reviewer.toml`**

```toml
name = "dobby-control-reviewer"
description = "Audit model export, runtime routing, and closed-loop comparison conditions."
developer_instructions = """
Trace the chosen model from export to the actual controller block and logged trial.
Compare the reference and runtime outputs on declared common inputs when saved.
Check baseline, gain, sample time, filter units, reference, payload, and limits.
Read saved artifacts and return evidence paths, observed settings, discrepancies,
and missing records in the chat. Keep project files intact.
"""
```

**`.codex/agents/dobby-evidence-reviewer.toml`**

```toml
name = "dobby-evidence-reviewer"
description = "Independently recompute robot trial metrics and bound manuscript claims."
developer_instructions = """
Recompute the specified metric from saved source data independently of its plot
or summary. Check sign, units, reference time, evaluation window, paired units,
and failures. Include a representative and an adverse condition when available.
Report the calculation, source locations, scope of each claim, and missing
evidence in the chat. Keep project files intact.
"""
```

동시에 열린 subagent 스레드를 3개로 제한하려면 프로젝트의 `.codex/config.toml`에 다음 값을 추가한다. 기존 `[agents]` 표에는 항목을 합친다. [Codex 설정 공식 문서](https://developers.openai.com/codex/config-reference#agents)

```toml
[agents]
max_concurrent_threads_per_session = 3
```

Custom agent는 상위 세션의 sandbox와 도구 권한을 상속한다. 로컬 파일 쓰기를 권한 수준에서 막으려면 **상위 검토 세션**을 read-only로 설정한다. 작성이 필요한 단계는 통합 담당이 승인된 쓰기 권한으로 진행한다. 기본 `explorer`로 시작하려면 다음 프롬프트의 역할 이름을 바꾸고 검토 질문을 각각 전달한다. [Codex 권한과 Subagent](https://developers.openai.com/codex/subagents#approvals-and-sandbox-controls)

## 3. 메인 채팅에 붙여 넣을 요청

대괄호를 현재 실험 값으로 채운다.

```text
이 비교를 subagent 3개로 병렬 검토해줘.
세 검토자에게 [비교 명세], [코드 ref], [모델·설정 버전], [trial 목록]을
공통 입력으로 줘. 바뀐 블록은 [FF], 고정 조건은 [gain·reference·제한]이야.

- dobby-learning-reviewer는 [split·학습 manifest]에서 데이터 예산과
  모델 버전, test 누수를 확인해줘.
- dobby-control-reviewer는 [export/설정/실행 로그]에서 모델 연결,
  동일 입력의 출력, runtime 설정과 보호 한계를 확인해줘.
- dobby-evidence-reviewer는 [원신호·지표 식·평가 창]에서 대표 조건과
  불리한 조건의 값을 계산해 [표나 Figure]와 대조해줘.

검토 범위는 저장 자료 읽기와 재계산이고, 세 결과는 응답으로 받아줘.
각 결과는 상태(일치·차이·미확인), 파일·행 또는 trial ID, 관찰과 영향,
추가 확인 항목을 담아줘. 세 결과가 모두 오면 공통 조건을 확인하고,
상충하는 지점은 원자료에서 재검산해 종합해줘.
```

가볍게 시험하려면 근거 검토자 한 명에게 [가상 비교 CSV](paired_control_metrics.csv)의 여섯 조건을 읽히고, 각 RMSE에 대해 `learned − baseline`의 부호·중앙값과 Heavy payload를 직접 계산하게 한다. 토크 예측오차가 감소한 5개 조건과 추종오차가 감소한 3개 조건을 구분하고, CSV에 있는 근거 범위까지 보고하게 한다. 이 연습은 조건별 집계값의 검산이다.

## 4. 통합 담당이 끝낼 일

1. **자료가 같은지 대조한다.** 코드·모델 ref, 비교 단위, baseline, 제어 설정, 원자료 경로를 확인한다. 입력 차이와 누락은 결과에 표시한다.
2. **상충하는 값의 출처를 다시 계산한다.** 예를 들어 외란 이후 추종오차가 다르면 실제로 사용한 시간 원점과 평가 창부터 대조한다. 확인한 위치와 판정 근거를 남긴다.
3. **수정과 다음 단계를 연결한다.** 승인된 범위에서 담당 파일을 수정하고, 바뀐 단계에서 검증을 다시 수행한다. 최종 Figure와 주장 기록에 trial ID, 값, 예외, 아직 확인할 조건을 연결한다.
