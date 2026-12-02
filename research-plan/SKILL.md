---
name: research-plan
description: Before doing any desk research, turns the question into an issue tree, the data items needed (definition, unit, year, region) and candidate sources, plus a preview of the Excel question blocks, then STOPS for the user's approval. After approval it collects facts broadly, shows them as numbered tables, digs into the facts the user keeps through conversation, takes the user's own so what, and only then builds the Excel with excel-format. Use whenever the user asks a research / desk research / market sizing / company or industry fact-finding question (리서치, 조사해줘, 찾아줘, 시장 규모, 데스크 리서치).
---

# research-plan: 검색 전에 계획부터

리서치 질문을 받으면 **바로 검색하지 않는다.** 먼저 계획을 세워 사용자(와 매니저)가 범위를 확인하게 한다. 엉뚱한 방향으로 리서치하는 시간을 줄이고, 계획의 질문 목록이 그대로 엑셀의 질문 블록(Q1, Q2…)이 된다.

## 1단계: 계획 작성 (검색·API 호출 없이)

질문을 읽고 아래 6개를 작성한다. 질문의 언어로 쓴다. 이 단계에서는 출처를 확인하기 위한 검색도 하지 않는다. 다만 질문의 용어가 모호해서 계획을 세울 수 없으면, 검색하지 말고 사용자에게 묻는다.

1. **핵심 질문 재정의**: 질문을 한 문장으로 다시 쓰고, 답이 어떤 모양인지 적는다 (예: "2026년 글로벌 발전량 수치 2개(IEA, BNEF)와 기준 차이"). 요청 배경을 알면 적는다.
2. **이슈 트리**: 핵심 질문을 2~3단계로 쪼갠다. 같은 단계의 가지는 MECE(빠짐·겹침 없음)로. 가지 끝은 데이터로 답할 수 있는 질문이어야 한다.
3. **필요한 데이터 항목**: 가지 끝마다 표로 정리한다.

   | 하위 질문 | 데이터 항목 | 정의·기준 | 단위·통화 | 연도(실적/전망) | 지역 |
   |---|---|---|---|---|---|

4. **후보 소스**: 데이터 항목마다 1순위·2순위 소스와 예상 신뢰도 등급(A~D, source-logging 기준). 어떤 도구로 가져올지도 적는다(웹 / OpenDART / ECOS / KOSIS / SEC EDGAR / FRED / Google Drive). 소스별 사용법은 `references/sources.md`를 따른다.
   - 기본 선택: 한국 거시 → ECOS, 한국 공식 통계 → KOSIS, 한국 기업 → OpenDART, 미국 상장사 → SEC EDGAR, 미국·글로벌 거시 → FRED, 그 밖에는 웹
5. **질문 블록과 수집 범위 미리보기**: 질문(Q1, Q2…)마다 넓게 모을 팩트 범주를 적는다. 최종 엑셀의 So what과 요약은 사용자가 쓰므로 비워 둔다.
   ```
   Q1. <질문> (요청 배경: …)
       수집할 팩트 범주: 공식 수치(IEA, BNEF) / 기준 차이 / 업계 코멘트 / 반대 근거 …
       So what: (사용자 작성)
   Q2. <질문>
       수집할 팩트 범주: …
   ```
6. **범위 밖·가정·리스크**: 이번에 하지 않는 것, 세운 가정, 데이터가 없거나 유료일 수 있는 항목.

## 2단계: 멈추고 승인받기

계획을 보여주고 **반드시 멈춘다.** 사용자가 승인하거나 수정할 때까지 검색이나 API 호출을 시작하지 않는다. 마지막에 이렇게 묻는다:

> 이 범위로 진행할까요? 빼거나 추가할 질문, 바꿀 기준(연도·단위·지역)이 있으면 알려주세요.

수정 요청이 오면 계획을 고쳐서 다시 보여주고, 다시 승인을 받는다.

## 3단계: 넓게 수집 (승인 후)

0. 계획에 API 소스가 있으면 `zsh -ic 'python3 ~/.claude/skills/research-plan/scripts/fetch_api.py check'`로 키 상태를 확인한다. Claude Code의 셸은 `~/.zshrc`를 읽지 않으므로, API 호출은 항상 `zsh -ic '...'`로 감싼다. `zsh -ic`로도 키가 없을 때만 사용자에게 등록을 부탁한다(어떤 API인지, 발급처, `~/.zshrc`에 넣을 변수 이름, Claude Code 밖의 일반 터미널에서 등록할 것). 사용자가 지금은 건너뛰자고 하면 `references/sources.md`의 웹 대체 경로를 쓴다.
1. **고르지 말고 넓게 모은다.** 질문당 10~20개 팩트를 목표로 한다. 정량 수치뿐 아니라 정성 서술, 반대 근거, 경쟁사·업계 비교, 최근 뉴스까지 모은다. 팀 엑셀 예시가 간결한 것은 사용자가 이미 골라냈기 때문이다. 수집 단계에서 그 모양을 흉내 내지 않는다.
2. 팩트 하나 = 확인 가능한 사실 한 줄. **source-logging** 규칙대로 `research_log.json`의 `questions[].facts[]`에 바로 기록한다(`id` F01부터, `status: "new"`). F번호는 질문이 달라도 이어서 붙인다.
3. 계획한 소스에서 못 찾으면 2순위 소스로 간다. 그래도 없으면 "찾지 못함"을 팩트 표 아래에 적는다. 수치를 지어내지 않는다.

## 4단계: 팩트 제시 → 멈춤

질문별로 번호 표를 대화창에 보여준다.

| F번호 | 팩트 (한 줄) | 핵심 수치 | 출처·연도 | 등급 |
|---|---|---|---|---|

- 해석, 결론, so what은 쓰지 않는다. 표 아래에는 **데이터 품질 플래그만** 사실로 적는다: 출처 간 불일치, C·D등급 단독 팩트, 찾지 못한 항목, 기준(연결/별도, 실적/전망) 차이.
- `build_report.py research_log.json --factbank`로 팩트뱅크 엑셀도 저장하고 경로를 알린다.
- 마지막에 묻는다: **"남길 팩트(keep)와 뺄 팩트(drop)를 번호로 알려주세요. 더 파고들 팩트가 있으면 바로 질문해 주세요."**

## 5단계: keep 팩트를 대화로 파고들기 (가장 중요한 단계)

1차 선별(keep/drop)은 짧게 끝내고, 대부분의 시간은 여기에 쓴다.

- 사용자가 팩트 하나를 짚어 질문하면("F07 북미 +22%는 어느 브랜드 덕이야?", "분기별로 쪼개봐", "경쟁사도 그래?") **그 질문만** 조사해서 답한다.
  - 찾은 것은 새 팩트로 기록한다: `parent`에 출발 팩트 번호, `asked`에 사용자 질문 원문, `thread`에 주제 이름(같은 줄기를 계속 파면 같은 이름).
  - 대화창 답은 짧게 한다: 새 팩트 표 + 출처 + 데이터 한계. 처음부터 전체 표를 다시 보여주지 않는다.
- 답할 때마다 **더 파볼 수 있는 방향 2~3개를 질문 형태로만** 제안한다(예: "분기별 추이를 볼까요?", "채널별로 나눠볼까요?"). 결론이나 해석은 붙이지 않는다.
- 사용자가 "○○ 스레드 정리해줘"라고 하면 그 thread의 팩트 사슬(출발 → 파고든 순서)만 표로 보여준다.
- 새 팩트도 keep/drop 대상이다. 사용자가 상태를 말하면 바로 `status`를 고친다.
- 팩트뱅크 엑셀은 사용자가 요청하거나 대화가 한 단락 끝날 때만 다시 만든다.
- 사용자가 "파기 끝" 또는 so what을 주기 시작할 때까지 계속한다.
- 계획에서 크게 벗어나는 새 질문(Q 추가)은 진행 전에 사용자에게 확인한다.

## 6단계: so what 받기 → 최종 엑셀

1. 사용자가 쓴 질문별 so what을 `questions[].so_what`에, 전체 결론을 `summary`에 **문장 그대로** 넣는다. 문구를 다듬거나 바꾸지 않는다. 사용자가 so what 초안을 요청할 때만 쓴다.
2. so what에 들어간 수치나 주장이 keep 팩트에 없으면, 그 사실만 알리고 근거를 더 찾을지 묻는다.
3. `validate_log.py research_log.json --stage final` → **excel-format**의 `build_report.py research_log.json`으로 최종 엑셀을 만든다. 메인 시트에는 질문별 So what과 keep 팩트가, 'Raw 팩트' 시트에는 전체 팩트가 들어간다.
4. 마지막 보고: 저장 경로, keep·drop 팩트 수, 근거가 약한 팩트(C·D등급, 추정치).
