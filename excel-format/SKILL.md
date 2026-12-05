---
name: excel-format
description: Builds the fact-bank Excel (all collected facts) and the team-standard research Excel report (one-sheet Q&A layout copied from ~/Desktop/리서치 보고 엑셀 포맷.xlsx — summary block, then per question 답변|근거|출처 rows with sources) from a validated research_log.json. The final report combines the user's own so what with the facts they kept. Use whenever research results need to go into an Excel / xlsx file, or the user asks to organize, 정리, or report research in Excel (엑셀 정리, 리서치 보고 엑셀).
---

# excel-format: 팀 표준 리서치 엑셀

리서치 결과는 항상 이 스킬로 엑셀에 정리한다. 포맷을 손으로 다시 만들지 말고 아래 스크립트를 쓴다. 기준 파일은 `~/Desktop/리서치 보고 엑셀 포맷.xlsx`다.

## 두 가지 파일

| 모드 | 명령 | 언제 | 내용 |
|---|---|---|---|
| 팩트뱅크 | `build_report.py research_log.json --factbank` | 수집 직후, 파고들기 중 요청 시 | 시트 1개, 전체 팩트 표 (질문, F번호, 상태, 스레드, 상위 F번호, 파고든 질문, 팩트, 수치, 출처, URL, 발행, 등급), 필터·틀 고정 |
| 최종 보고서 | `build_report.py research_log.json` | 사용자가 so what을 준 뒤 | 메인 시트(팀 포맷) + 'Raw 팩트' 시트(전체 팩트와 keep/drop 상태) |

- 최종 보고서는 `--stage final` 검증을 통과해야 만들어진다: `summary`(사용자 전체 결론), 질문별 `so_what`(사용자 원문), keep 팩트 1개 이상.
- **so what과 summary는 사용자 문장 그대로 쓴다.** Claude가 지어내거나 다듬지 않는다(사용자가 초안을 요청할 때만 예외).
- 예전 형식(`answers`만 있는 로그)도 그대로 빌드된다.

## 빨간 표시 → keep (최종 보고서 전에)

사용자는 엑셀에 넣을 내용을 Claude Doc 초안에서 빨간색으로 표시한다. 최종 보고서를 만들기 전에 이 표시로 keep을 정한다.

1. 문서를 읽는다: `mcp__claude_ai_Claude_Docs__read`에 `{"kind":"view"}` (길면 `next`로 이어 읽기). 표시는 `<textColor color='red'>…</textColor>`와 `<highlight color='pink'|'red'>…</highlight>` 둘 다로 본다. 빨간 셀 배경(`background` #fbebeb)이 있으면 그 셀도 표시로 본다.
2. 표시된 문구를 `research_log.json`의 팩트에 맞춘다: ① `doc_quote`가 표시 문구와 겹침 → ② 같은 섹션(`section`)에서 수치·고유명사가 같은 팩트. 하나의 문장이 여러 팩트에 걸리면 모두 맞춘다.
3. **바꾸기 전에 확인 표를 보여준다**: 표시 N개 → 맞춘 팩트 M개(섹션, F번호, 팩트 한 줄, 표시 문구), 맞출 팩트가 없는 표시 K개(새로 기록할지 물음), 팩트가 아닌 해석 문장(추정·의견)은 so what 후보로 따로 나열.
4. 사용자가 확인하면 맞춘 팩트를 `keep`, 나머지는 `drop`으로 바꾸고 아래 순서로 간다.

## 순서

1. `research_log.json`이 source-logging 스킬 형식으로 완성되어 있는지 확인한다. 최종 보고서면 위의 "빨간 표시 → keep"을 먼저 끝낸다.
2. 검증: `python3 ~/.claude/skills/source-logging/scripts/validate_log.py research_log.json --stage final` (팩트뱅크는 `--stage collect`) → ERROR가 0개여야 한다. build_report.py도 같은 검증을 자동으로 돌린다.
3. 생성: `python3 ~/.claude/skills/excel-format/scripts/build_report.py research_log.json` (팩트뱅크는 `--factbank` 추가)
   - 기본 저장 위치: `~/Desktop/YYMMDD_<topic>_리서치_v1.xlsx` (영어면 `_Research_v1`)
   - 다른 폴더: `--out-dir <폴더>` / 정확한 경로: `--out <파일.xlsx>`
   - 같은 이름의 파일이 있으면 덮어쓰지 않고 `_v2`, `_v3`…으로 저장한다.
4. 저장된 전체 경로와 WARNING 목록을 사용자에게 알린다.

## 스크립트가 만드는 레이아웃 (예시 파일 그대로)

```
행1  [답변 요약]\n<summary>                        A:C 병합, 굵게, 하늘색 #CAEEFB
행2  (빈 행)
     Q1. <질문> (요청 배경: <background>)          A:C 병합, 가운데, 파랑 #83CBEB
     So what: <사용자 so_what>                      A:C 병합, 굵게, 하늘색 (facts 형식일 때)
     답변 | 근거 | 출처                             파랑 #83CBEB
     (facts 형식: keep 팩트만, 파고든 팩트는 출발 팩트 바로 아래.
      답변 칸 = "[F번호] 팩트", 근거 칸 = detail + "파고든 경로: F07 → "질문"")
     <answer> | <rationale>                       | <URL, 하이퍼링크>
              | 계산: <calculation> (계산값만)      | 발행 2026-02 / 접근 2026-12-02 / 신뢰도 A
              | [출처: IEA, 2026]                  |
     (빈 행)
     Q2. ...
```

- 메인 시트 열 너비 A=30 / B=62 / C=48, 맑은 고딕 12pt, 줄바꿈, 세로 가운데 정렬, 테두리 없음
- 수식 없음: 예시 파일처럼 모든 값은 고정 텍스트. 계산한 값은 근거 칸에 계산식을 글로 남긴다.
- 헤더 문구는 `language`에 따라 한국어(답변/근거/출처) 또는 영어(Answer/Rationale/Source)

## 내용 작성 규칙 (research_log.json을 쓸 때)

- **summary / so_what**: 사용자가 쓴 문장을 그대로 넣는다. (예전 형식에서 Claude가 쓸 때는 핵심 수치와 기준을 넣어 1~3줄로.) 예: `2026년 기준 글로벌 발전량(TWh)은 IEA 약 33,000 TWh, Bloomberg(BNEF) 32,567 TWh (둘 다 공급 기준)`
- **facts[].text**: 확인 가능한 사실 한 줄과 수치. 해석을 섞지 않는다. **facts[].detail**(선택): 어디서 어떻게 얻었는지, 계산·기준 설명.
- **answer** (예전 형식): 한 줄 = 출처 하나의 결론. `출처명: 수치 단위` 다음 줄에 `(기준)`. 예: `IEA: 약 33,000 TWh\n(공급 기준)`
- **rationale**: 수치를 어디서 어떻게 얻었는지와 판단 논리. 추정이면 "~로 판단 / 추정"으로 끝맺는다. `[출처: …]` 태그는 스크립트가 붙이므로 직접 쓰지 않는다. 원문 위치(location)는 research_log.json에만 남기고 엑셀에는 넣지 않는다 (사용자 요청, 2026-12-02). rationale에도 원문 위치를 적지 않는다.
- 수치 표기: 천 단위 쉼표(`32,567`), 단위는 수치 뒤 또는 괄호(`(TWh)`), 통화는 코드 또는 기호와 기준연도(`USD bn, 2025년 명목`), 연도는 `2026년` / `FY2025`. 실적인지 전망인지 밝힌다.
- 출처마다 수치가 다르면 답변 행을 출처별로 나눈다 (예시의 IEA 행 / Bloomberg 행처럼).
