---
name: source-logging
description: Forces every number found during desk research to carry its source name, URL, publication date, access date, exact location in the original (page / table / figure), a reliability grade (A–D) and how it was derived, recorded in research_log.json. Use whenever doing desk research, collecting figures or statistics, citing a number, or preparing data for a research Excel report. 리서치, 수치 수집, 출처 기록, 데스크 리서치.
---

# source-logging: 모든 수치에 출처를 붙인다

컨설팅에서는 출처를 추적할 수 없는 숫자는 쓸 수 없다. 이 스킬은 리서치 중 찾은 **모든 수치**를 `research_log.json`에 기록하게 한다. 이 파일은 excel-format 스킬이 엑셀을 만드는 입력이고, 나중에 검증할 때 대조하는 근거다.

## 절대 규칙

1. **원문을 열어 확인하는 것이 기본이고, 못 열었으면 확인 수준을 기록한다.** 가능한 한 WebFetch(또는 API 응답, Drive 원본 파일)로 원문을 열어 수치가 그 자리에 있는지 확인한다. 원문을 못 열었으면 버리지 말고 출처의 `verification`에 확인 수준을 적고, 초안에는 라벨을 붙여 쓴다(research-plan `references/draft_standard.md` 3절).

   | `verification` | 뜻 | 등급 상한 | 초안 라벨 |
   |---|---|---|---|
   | `original` (기본값) | 원문(공시·보고서·통계·기사 본문)을 직접 열어 확인 | A | 없음 |
   | `cited` | 원 보고서는 못 보고, 그것을 인용한 기사·요약만 열어 확인 | B | "(○○ 인용 기사 기준)" |
   | `excerpt` | 페이지가 열리지 않아 검색 결과 발췌문만 봄 | C | "(발췌문만 확인)" + 문서 끝 '출처에 대한 주의' |

   - 기억이나 AI 요약에만 있는 수치는 인용하지 않는다. 출처 없는 업계 통념은 팩트에 `verification: "general"`을 적고(`source_ids` 비워도 됨) 초안에 "(일반 지식, 확인 필요)"를 붙인다. 수치는 넣지 않는다.
2. **수치 하나마다 출처 하나 이상.** 출처 없는 수치는 로그에 넣지 않고, 답변에도 쓰지 않는다.
3. **원문 위치를 구체적으로 적는다.** "보고서 참고"는 안 된다. `p.12, 표 3`, `Figure 2.1`, `Supply 섹션 그래프`, `사업보고서 II-4. 매출실적`, `us-gaap:Revenues, FY2025 10-K`처럼 다른 사람이 바로 찾아갈 수 있게 적는다.
4. **산출 방식을 구분한다.**
   - `as_reported`: 원문 수치 그대로
   - `calculated`: 원문 수치로 직접 계산함. `calculation`에 계산식을 적는다 (예: `"32,567 = Σ 기술별 발전량 (BNEF 엑셀 'Generation' 시트, ETS 시나리오)"`)
   - `estimated`: 원문에 명시되지 않아 판단·추정함. 답변·근거 문장에 "~로 판단", "~로 추정"을 쓴다.
5. **출처끼리 수치가 다르면 둘 다 기록**하고, 차이 원인(기준: 공급/소비, 연도: 실적/전망, 정의, 단위, 환율)을 근거 칸에 적는다. 하나를 임의로 고르지 않는다.
6. **회사 수치는 DART·회사 IR로, 한 비공식 출처에 기대지 않는다.** 팩트 3개 정도가 기준이고, 유용한 내용이 많으면 더 써도 된다. 기사로만 찾은 회사 수치는 기사가 회사 자료를 인용했는지 확인하고, 아니면 3개 출처 교차검증 후 "(교차검증, 확인 필요)", 그것도 안 되면 "(확인 필요)". 같은 주장은 매체 2~3곳으로 달고, 다른 주장도 함께 기록한다. `validate_log.py`는 A등급이 아닌 출처가 팩트 4개 이상에 쓰이면 점검하라고 알린다(오류 아님) (research-plan `references/draft_standard.md` 3절).
7. **기준을 함께 적는다**: 단위, 통화, 기준연도(실적 vs 전망), 지역, 정의(예: 공급 기준, 연결 기준).
7. 접근일(`accessed`)은 실제로 원문을 연 날짜(오늘)다. 날짜를 지어내지 않는다. 발행일을 찾을 수 없으면 `"unknown"`이라 쓰고 이유를 `note`에 적는다.

## 신뢰도 등급

| 등급 | 기준 | 예시 |
|---|---|---|
| **A** | 1차 출처: 데이터를 직접 만든 기관의 원문 | 정부·통계청 통계, OpenDART·SEC EDGAR 공시 원문, IEA·IMF·World Bank 원 보고서, 기업 IR 원자료 |
| **B** | 공신력 있는 2차 출처, 또는 방법론이 공개된 민간 데이터 | BNEF·McKinsey·Gartner 등 주요 리서치 기관, 메이저 언론이 1차 출처를 명시해 인용한 기사 |
| **C** | 업계·기업 홍보 자료, 원 출처가 불명확한 2차 인용 | 협회 보도자료, 기업 블로그, 원 출처 없는 기사 |
| **D** | 검증 어려움. **단독으로 답변 근거로 쓰지 않는다** | 개인 블로그, 커뮤니티, 출처 없는 추정치 |

C·D 등급만 있는 수치는 답변에 "(신뢰도 낮음, 추가 검증 필요)"를 붙이고 사용자에게 알린다.

## research_log.json 형식

작업 폴더(보통 현재 디렉터리)에 저장한다. 리서치를 진행하면서 수치를 찾을 때마다 바로 추가한다.

```json
{
  "topic": "글로벌_발전량",
  "language": "ko",
  "summary": "2026년 기준 글로벌 발전량(TWh)은 IEA 약 33,000 TWh, Bloomberg(BNEF) 32,567 TWh (둘 다 공급 기준)",
  "sources": [
    {
      "id": "S1",
      "name": "IEA",
      "title": "Electricity 2026 – Supply",
      "url": "https://www.iea.org/reports/electricity-2026/supply",
      "published": "2026-02",
      "accessed": "2026-12-02",
      "location": "Supply 섹션, 글로벌 발전량 그래프",
      "grade": "A",
      "verification": "original",
      "note": ""
    }
  ],
  "questions": [
    {
      "id": "Q1",
      "question": "IEA·Bloomberg 기준 2026년 글로벌 발전량(TWh)은 얼마인가?",
      "background": "자체 raw data가 두 소스 대비 살짝 작다는 지적 확인",
      "answers": [
        {
          "answer": "IEA: 약 33,000 TWh\n(공급 기준)",
          "rationale": "IEA Electricity 2026 – Supply 섹션 그래프 기준 (원문 보고 시 사진 첨부)",
          "source_ids": ["S1"],
          "figures": [
            {
              "label": "2026년 글로벌 발전량 (IEA)",
              "value": 33000,
              "unit": "TWh",
              "currency": null,
              "year": "2026",
              "basis": "공급 기준, 전망치",
              "method": "as_reported",
              "calculation": "",
              "source_id": "S1"
            }
          ]
        }
      ]
    }
  ]
}
```

### 팩트뱅크 형식 (기본, 2026-12 이후)

질문마다 `answers` 대신 `facts`를 쓴다. 넓게 모은 사실을 하나씩 쌓고, 사용자가 고르고 파고든 기록이 남는 형식이다.

```json
{
  "id": "Q3",
  "section": "4. 부문·지역 구성과 변화",
  "question": "사업 부문별·지역별 매출 구성은 어떻게 바뀌었고 왜인가?",
  "so_what": "(사용자가 쓴 문장 그대로, 최종 단계에서만)",
  "facts": [
    {
      "id": "F07",
      "text": "2025년 북미 매출 6,407억원, 전년 대비 +21.9%",
      "detail": "연결 주석 4 지역 공시, 2024년 5,256억원과 비교",
      "figures": [{ "label": "북미 매출 2025", "value": 6407, "unit": "억원", "currency": "KRW", "year": "2025년", "basis": "연결", "method": "calculated", "calculation": "640,745백만원 ÷ 100", "source_id": "S1" }],
      "source_ids": ["S1"],
      "status": "keep",
      "parent": null,
      "thread": "북미 성장 요인",
      "asked": null
    },
    {
      "id": "F31",
      "text": "라네즈 '글레이즈 크레이즈 틴티드 립세럼' 판매 호조로 미주 립 카테고리 입지 강화",
      "figures": [],
      "source_ids": ["S1"],
      "status": "new",
      "parent": "F07",
      "thread": "북미 성장 요인",
      "asked": "북미 +22%는 어느 브랜드 덕이야?"
    }
  ]
}
```

- 질문 항목 하나 = 초안 섹션 하나. `section`(선택)에 섹션 제목(예: `"5. 손익 구조와 판관비"`), `question`에 "이 섹션이 답할 것"을 쓴다.
- `id`: F01, F02… 질문이 달라도 번호는 이어서 붙이고 중복하지 않는다.
- `verification`(선택): 팩트가 출처 없는 일반 지식이면 `"general"`. 이때만 `source_ids`를 비울 수 있고 `figures`는 비워야 한다.
- `status`: `new`(아직 안 고름) / `keep` / `drop`. 사용자가 정한 대로만 바꾼다. 최종 엑셀 전에는 사용자가 문서에 한 빨간 표시로 정한다(excel-format "빨간 표시 → keep").
- `parent`·`asked`·`thread`: 파고들기로 찾은 팩트에만 적는다. 어떤 질문을 따라 여기까지 왔는지 남기는 기록이다.
- `doc_quote`(선택, 파고들기 팩트에는 필수): 이 팩트를 쓴 문서 문장 일부를 30~80자 그대로 옮긴다. 빨간 표시를 팩트에 맞출 때 쓴다.
- `text`에는 해석을 섞지 않는다. 수치가 있으면 `figures`에 모두 기록한다(규칙 2~4 동일).
- `so_what`과 최상위 `summary`는 사용자 문장 그대로 넣는다. 수집 중에는 비워 둔다.
- 검증: 수집·파고들기 중에는 `validate_log.py research_log.json --stage collect`, 최종 엑셀 전에는 `--stage final`.

### 예전 형식 (answers)

위 예시처럼 `answers`에 답변 행을 바로 쓰는 형식도 계속 검증·빌드된다.

필드 설명:
- `topic`: 파일명에 쓰일 짧은 주제 (공백 대신 `_`)
- `language`: `"ko"` 또는 `"en"`. **사용자가 질문한 언어**를 따른다.
- `summary`: 엑셀 맨 위 `[답변 요약]` 칸에 들어갈 결론. 핵심 수치 + 기준을 1~3줄로.
- `sources[].published`: `YYYY`, `YYYY-MM`, `YYYY-MM-DD` 또는 `"unknown"`
- `sources[].accessed`: `YYYY-MM-DD`
- `answers[]`: 엑셀의 답변 한 줄. `figures`는 그 답변에 나온 수치 각각 (수치 없는 정성 답변이면 빈 배열 가능, 단 `source_ids`는 필수)
- `figures[].method`: `as_reported` / `calculated` / `estimated`. `calculated`면 `calculation` 필수.

## 검증

로그를 쓴 뒤, 그리고 엑셀을 만들기 전에 반드시 실행한다:

```bash
python3 ~/.claude/skills/source-logging/scripts/validate_log.py research_log.json --stage collect   # 수집·파고들기 중
python3 ~/.claude/skills/source-logging/scripts/validate_log.py research_log.json --stage final     # 최종 엑셀 전
```

`ERROR`가 하나라도 있으면 고친 뒤 다시 실행한다. `WARNING`은 사용자에게 보고한다(예: D등급 단독 근거, 답변에 없는 수치).
