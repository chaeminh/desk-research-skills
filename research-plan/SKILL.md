---
name: research-plan
description: Before doing any desk research, turns the question into a purpose-driven MECE issue tree whose branches become the sections of a research draft, with data items and candidate sources, then STOPS for the user's approval. After approval it writes a deep, structured research draft as a Claude Doc (each section opens with a governing thought, then tables, the why behind the numbers, comparisons and caveats, with inline sources), logs every fact in research_log.json, deepens the draft through conversation, takes the user's own so what and can finish with the Excel report. Use whenever the user asks a research / desk research / industry study / market sizing / company fact-finding question (리서치, 조사해줘, 찾아줘, 산업 스터디, 시장 규모, 데스크 리서치).
---

# research-plan: 목적에서 출발한 이슈트리 → 깊이 있는 초안 → 대화로 파고들기

목표 수준은 `references/draft_standard.md`의 기준 예시(호주 스틱·로봇청소기 산업 스터디)다. **시작 전에 이 파일을 읽는다.**
산출물의 중심은 팩트 표가 아니라 **목적에 맞춰 MECE하게 나눈 섹션마다 "왜 이렇게 돌아가는가"를 설명하는 초안 문서**다. 팩트는 그 뒤에서 `research_log.json`에 기록된다.

## 1단계: 계획 작성 (검색·API 호출 없이)

이 단계에서는 검색하지 않는다. 질문의 언어로 쓴다.

1. **목적과 핵심 질문**: 이 리서치를 어디에 쓰는지(프로젝트 사전학습, 면접 준비, 의사결정, 보고)와 읽는 사람을 적고, 핵심 질문을 "이걸 다 읽으면 ~를 말할 수 있어야 한다 / ~를 판단할 수 있어야 한다" 형태로 한 문장으로 쓴다. **목적을 모르면 이슈트리를 세우기 전에 묻는다** (목적, 초점 지역·제품, 쓸 수 있는 시간 정도만, 2~3개).
2. **이슈트리 = 초안의 목차**:
   - 일반 체크리스트(기본 정보 / 재무 / 사업 / 시장 / 전략)나 주제별 목차를 그대로 쓰지 않는다. **먼저 케이스 유형(신시장·성장 전략·산업/시장성·수익성·M&A·경쟁대응·신제품·가격·의사결정)을 고르고 `draft_standard.md` 5절대로 케이스 마스터 파일의 해당 시트 구조(Clarification → Structuring, 판단 순서)를 따른다.** 맞는 유형이 없을 때만 6절 템플릿(산업 / 기업 / 시장 규모)을 출발점으로 쓴다.
   - Clarification 중 공개 자료로 답할 수 없는 것(정량 목표, 범위, 예산)은 계획과 함께 사용자에게 묻는다.
   - 1단계 가지 하나 = 초안의 섹션 하나. 각 가지 아래 2단계 하위 질문 2~4개. 가지 끝은 데이터로 답할 수 있어야 한다.
   - 섹션 순서는 이해의 순서로 둔다 (기초 → 큰 구조 → 플레이어 → 경제성 → 대상 시장 → 채널 → 경쟁 → 운영 → 목적 관점).
3. **MECE 체크**: 섹션마다 "다루는 것 / 다루지 않는 것(어느 섹션이 담당)"을 한 줄씩 적어 빠짐·겹침이 없음을 보여준다.
4. **필요한 데이터 항목과 후보 소스**: 섹션별로 표로 정리한다.

   | 섹션 | 하위 질문 | 데이터 항목 | 정의·기준 | 단위·연도·지역 | 1순위 / 2순위 소스 (도구, 예상 등급) |
   |---|---|---|---|---|---|

   - 소스 폭을 넓게 잡는다: 공시·IR·실적 발표, 정부 통계, 산업 협회, 리서치 기관, 소비자 조사, 업계지·주요 언론, 리테일러·자사몰 가격, 경쟁사 자료. 한 종류(예: DART)에 몰리지 않게 한다.
   - 기본 도구: 한국 거시 → ECOS, 한국 공식 통계 → KOSIS, 한국 기업 → OpenDART, 미국 상장사 → SEC EDGAR, 미국·글로벌 거시 → FRED, 그 밖에는 웹. 사용법은 `references/sources.md`.
5. **초안 목차 미리보기**: 섹션 제목 + "이 섹션이 답할 것" 한 줄. 맨 앞 '핵심 요약', 끝에 '목적 관점: 이슈트리와 가설', '용어·확인 필요 항목'이 붙는다는 것도 보여준다.
6. **범위 밖·가정·리스크**: 이번에 하지 않는 것, 세운 가정, 유료 데이터(GfK·NIQ·유로모니터 등)라 공개 자료로는 못 볼 항목.

## 2단계: 멈추고 승인받기

계획을 보여주고 **반드시 멈춘다.** 승인 전에는 검색·API 호출을 하지 않는다. 마지막에 묻는다:

> 이 이슈트리(초안 목차)로 진행할까요? 빼거나 추가할 섹션, 바꿀 기준(연도·단위·지역)이 있으면 알려주세요.

수정 요청이 오면 고쳐서 다시 보여주고 다시 승인을 받는다.

## 3단계: 초안 문서 뼈대 만들기 (승인 직후, 첫 도구 호출)

승인되면 **먼저 Claude Doc 뼈대를 만든다** (사용자가 채워지는 과정을 볼 수 있게). 검색보다 먼저다.

- `mcp__claude_ai_Claude_Docs__batch`로 새 문서를 만든다: 제목 `<대상> <산업/기업> 스터디 (<목적>)`, 날짜·작성자 블록, 그리고 섹션마다 `pending` 블록 하나 (`intent`에 섹션 제목과 "이 섹션이 답할 것").
- 링크를 사용자에게 알린 뒤 `mcp__claude_ai_Claude_Docs__guide`에서 `topic.index`(필요하면 `topic.editing`)를 읽고 그 규칙을 따른다.
- 이후 진행 상황은 짧게 한 줄씩 알린다 ("뼈대 완료, 지금 3. 글로벌 구조 조사 중").

## 4단계: 섹션별로 깊게 수집 → 바로 쓰기

섹션 하나씩 순서대로: **수집 → 기록 → 그 섹션 작성 → 다음 섹션.** (서브에이전트 없이 한 세션에서)

0. API 소스가 있으면 먼저 `zsh -ic 'python3 ~/.claude/skills/research-plan/scripts/fetch_api.py check'`로 키를 확인한다. API 호출은 항상 `zsh -ic '...'`로 감싼다. `zsh -ic`로도 키가 없을 때만 사용자에게 등록을 부탁한다(어떤 API인지, 발급처, `~/.zshrc` 변수 이름, Claude Code 밖 일반 터미널에서 등록). 건너뛰자고 하면 `references/sources.md`의 웹 대체 경로를 쓴다.
1. **섹션당 15~30개 팩트**를 모은다. 수치만이 아니라 메커니즘을 설명할 재료를 모은다: 추이(3년 이상), 경쟁사·기준선 비교, 회사가 밝힌 이유(실적 발표·IR 코멘트), 반대 근거, 최근 뉴스, 충돌하는 주장.
2. 모든 팩트는 **source-logging** 규칙대로 `research_log.json`에 바로 기록한다: `questions[]` 항목 하나 = 섹션 하나(`section`에 섹션 제목, `question`에 "이 섹션이 답할 것"), `facts[]`에 F01부터 이어서. 회사 수치(매출·이익·이익률·지역별 실적)는 DART·회사 IR을 먼저 찾아 그것을 출처로 단다. 공식 자료에 없으면 `draft_standard.md` 3절 "회사 수치는 회사 공식 자료로 인용한다"의 3단계를 따른다. 원문을 열지 못하고 발췌문만 본 출처는 `verification: "excerpt"`, 기사로만 확인한 출처는 `"cited"`로 기록한다.
3. 섹션을 **`draft_standard.md` 2절 구성대로** 쓰고 그 섹션의 pending 블록을 교체한다:
   지배 문장 → 표 → 왜·어떻게 → 비교·기준선 → 읽는 법·주의할 점 → 문장 끝 인라인 출처 링크.
   - 해석은 허용하되 3절 라벨((계산), (추정), (일반 지식, 확인 필요), (발췌문만 확인), (신뢰도 낮음))을 붙인다.
   - F번호는 문서에 쓰지 않는다(읽기용 문서). 대응 관계는 로그에 남는다.
4. 계획한 소스에서 못 찾으면 2순위로 간다. 그래도 없으면 "확인 필요"로 남기고 마지막 섹션에 모은다. **수치를 지어내지 않는다.**
5. 본문 섹션을 다 쓴 뒤 **핵심 요약**(전체 그림 2~3문장 + 기억할 N가지 + 필요하면 읽는 순서)과 **목적 관점**(이슈트리·초기 가설, 팀에 확인할 질문, 공개 자료로 바로 할 수 있는 분석), **용어·확인 필요 항목**(미확인 목록, 출처에 대한 주의)을 쓴다.
6. `draft_standard.md` 7절 체크리스트로 스스로 점검하고 고친다. `validate_log.py research_log.json --stage collect`도 돌린다.

## 5단계: 초안 전달 → 대화로 파고들기 (가장 중요한 단계)

초안 링크와 함께 대화창에는 짧게만 쓴다: 섹션 수, 팩트 수, 데이터 품질 플래그(출처 충돌, C·D등급 단독, 못 찾은 항목, 기준 차이). 그리고 묻는다:

> 초안을 읽고 이해 안 되는 부분이나 더 파고들 부분을 대화나 문서 댓글로 알려주세요.

- 사용자가 질문하면("로보락 판매비 2배는 어디에 썼어?", "분기별로 쪼개봐", "경쟁사도 그래?") **그 질문만** 조사한다.
  - 새 팩트는 `parent`(출발 팩트), `asked`(질문 원문), `thread`(주제 이름)를 붙여 기록한다.
  - 답은 **해당 섹션을 고쳐서** 반영하고(`mcp__claude_ai_Claude_Docs__update`), 대화창에는 바뀐 내용 요약 + 출처 + 데이터 한계만 쓴다. 문서 댓글로 온 질문은 그 댓글 스레드에 답한다.
- 답할 때마다 **더 파볼 방향 2~3개를 질문 형태로** 제안한다.
- 사용자가 틀렸다고 하거나 빼라고 한 내용은 문서에서 고치고, 해당 팩트를 `drop`으로 바꾼다. 사용자가 중요하다고 한 팩트는 `keep`으로 바꾼다.
- 계획에서 크게 벗어나는 새 섹션은 진행 전에 확인한다.
- 사용자가 "파기 끝"이라 하거나 so what을 주기 시작할 때까지 계속한다.

## 6단계: so what 받기 → 마무리 (엑셀은 선택)

1. 사용자가 쓴 섹션별 so what은 `questions[].so_what`에, 전체 결론은 `summary`에 **문장 그대로** 넣는다. 다듬지 않는다(초안을 요청할 때만 쓴다). 문서에도 사용자 문장 그대로 반영할지 묻는다.
2. so what의 수치·주장이 로그에 없으면 그 사실만 알리고 근거를 더 찾을지 묻는다.
3. 팀 엑셀이 필요하면: keep 팩트가 정해졌는지 확인 → `validate_log.py research_log.json --stage final` → **excel-format**의 `build_report.py research_log.json`. 팩트뱅크 엑셀(`--factbank`)은 요청할 때 만든다.
4. 마지막 보고: 문서 링크, (만들었다면) 엑셀 경로, 팩트 수, 근거가 약한 항목(C·D등급, 추정, 발췌문만 확인).
