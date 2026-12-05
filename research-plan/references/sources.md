# 소스별 사용법

어떤 소스든 **원문을 직접 열어 확인한 수치만** 쓴다 (source-logging 규칙 1).

## 어떤 소스를 고를까

| 찾는 것 | 1순위 | 등급 |
|---|---|---|
| 한국 거시 (금리, 환율, 통화량, GDP, 물가, 국제수지) | ECOS | A |
| 한국 공식 통계 (인구, 고용, 산업, 가계, 지역) | KOSIS | A |
| 한국 기업 (재무제표, 공시, 사업보고서) | OpenDART | A |
| 미국 상장사 (10-K/10-Q 재무, 공시) | SEC EDGAR | A |
| 미국·글로벌 거시 시계열 (GDP, CPI, 금리, 고용, 환율) | FRED | A (원 출처 기관 명시) |
| 그 밖의 모든 것 (시장 규모, 산업 보고서, 기사) | 웹 | 소스에 따라 A~D |
| 팀 내부 자료, 이전 리서치 | Google Drive | 원 출처 확인 전 C |

## API 공통 규칙 (OpenDART · ECOS · KOSIS · SEC · FRED)

모든 API는 이 스크립트로만 호출한다. curl로 직접 부르지 않는다.

```bash
F=~/.claude/skills/research-plan/scripts/fetch_api.py
python3 $F check            # 리서치 시작 전에 어떤 키가 설정되어 있는지 확인
```

- 키는 환경변수에서만 읽는다. **키 값을 출력하거나, 명령에 직접 쓰거나, 파일에 저장하지 않는다.**
- 스크립트는 stderr에 `LOG URL: ...`을 출력한다. 이것이 사람이 열어볼 수 있는 키 없는 원문 주소다. research_log.json의 `url`에는 **LOG URL이나 그보다 구체적인 원문 페이지**를 쓰고, API 요청 주소는 절대 쓰지 않는다.
- 응답이 크면 `--out <파일>`로 저장한 뒤 python3로 필요한 값만 뽑는다.
- 접근일 = 오늘. API 데이터는 `published`에 통계의 최종 갱신일·공시일을 쓴다.
- **키가 없으면 먼저 사용자에게 등록을 부탁한다.** 키를 대신 만들거나 추측하지 않는다. 안내할 내용:
  1. 어떤 API가 왜 필요한지 (예: "Q2의 기준금리 추이는 ECOS가 1차 출처입니다")
  2. 발급처: `python3 $F check` 출력의 `get_it`
  3. Claude Code 밖의 **일반 터미널 앱**에서 `~/.zshrc`에 `export <변수명>=...`를 추가하라고 안내한다. 대화창이나 `!` 명령으로 키를 입력하면 대화 기록에 남는다.
  4. 등록 후 Claude Code를 새로 시작하면 이어서 진행한다.
- 사용자가 "지금은 건너뛰자"고 하면 해당 사이트 웹 페이지를 WebFetch로 읽어 대체하고, 근거에 "웹사이트에서 직접 확인"이라 적는다.

## 1. 웹 (WebSearch + WebFetch)

- WebSearch로 원문 페이지를 찾고, **WebFetch로 그 페이지를 열어** 수치·발행일·위치를 확인한다. 검색 결과 요약문에 나온 숫자는 인용하지 않는다.
- 기사가 다른 보고서를 인용하면 가능한 한 원 보고서까지 찾아간다 (기사 = B/C, 원 보고서 = A/B).
- PDF는 페이지 번호를, 웹 보고서는 섹션·그림 번호를 `location`에 적는다.
- 유료 벽(Statista, BNEF 본문 등)에 막히면 무료로 공개된 요약·보도자료에서 확인 가능한 범위만 쓰고, 막힌 사실을 사용자에게 알린다.

## 2. OpenDART (`DART_API_KEY`)

```bash
python3 $F dart corpcode 삼성전자                      # 회사명 → corp_code (상장사가 먼저 나옴)
python3 $F dart company.json corp_code=00126380        # 기업 개황
python3 $F dart list.json corp_code=00126380 bgn_de=20250101 pblntf_ty=A   # 정기공시 목록
python3 $F dart fnlttSinglAcnt.json corp_code=00126380 bsns_year=2025 reprt_code=11011      # 주요 계정
python3 $F dart fnlttSinglAcntAll.json corp_code=00126380 bsns_year=2025 reprt_code=11011 fs_div=CFS  # 전체 재무제표
```
- `reprt_code`: 11011 사업보고서, 11012 반기, 11013 1분기, 11014 3분기 / `fs_div`: CFS 연결, OFS 별도
- 재무 응답의 `rcept_no`로 공시 원문 주소를 만든다: `https://dart.fss.or.kr/dsaf001/main.do?rcpNo=<rcept_no>`
- `location`: `<보고서명> (접수번호 <rcept_no>), <연결/별도> <재무제표 종류>, <계정명>, <당기/전기>`
- 금액 단위는 원(KRW)이다. 엑셀에는 억 원·조 원으로 바꾸고 `calculated`로 기록한다.
- 키 없을 때: `https://dart.fss.or.kr`에서 공시 원문을 찾아 WebFetch.

## 3. ECOS 한국은행 (`ECOS_API_KEY`)

```bash
python3 $F ecos StatisticTableList 1 1000                          # 통계표 목록 (이름으로 찾기)
python3 $F ecos StatisticItemList 1 100 722Y001                     # 통계표의 항목 코드
python3 $F ecos StatisticSearch 1 100 722Y001 M 202401 202412 0101000   # 데이터: 통계표, 주기(A/Q/M/D), 시작, 끝, 항목코드
python3 $F ecos KeyStatisticList 1 100                              # 100대 통계지표 (빠른 확인용)
```
- 기간 형식은 주기를 따른다: A `2024`, Q `2024Q1`, M `202401`, D `20240101`
- 응답의 `STAT_NAME`, `ITEM_NAME1`, `UNIT_NAME`, `TIME`을 그대로 기록한다.
- `url`: `https://ecos.bok.or.kr` (통계표를 검색해 찾은 페이지 주소가 있으면 그것)
- `location`: `ECOS <통계표명>(<통계표코드>), 항목 <항목명>(<항목코드>), <주기>, <기간>`
- 키 없을 때: `https://ecos.bok.or.kr` 통계검색을 WebFetch. 동작 확인만 할 때는 공식 `ECOS_API_KEY=sample`(최대 10행)을 쓸 수 있다.

## 4. KOSIS 통계청 (`KOSIS_API_KEY`)

```bash
python3 $F kosis statisticsSearch.do searchNm=장래인구추계              # 통계표 찾기 → ORG_ID, TBL_ID
python3 $F kosis Param/statisticsParameterData.do orgId=101 tblId=DT_1B01001 itmId=ALL objL1=ALL prdSe=Y startPrdDe=2020 endPrdDe=2025
```
- `prdSe`: Y 연, H 반기, Q 분기, M 월. 분류가 여러 단계면 `objL2=`, `objL3=`…을 추가한다.
- 데이터가 너무 많으면(4만 셀 초과 오류) `itmId`·`objL1`을 구체적인 코드로 좁힌다.
- `orgId`와 `tblId`를 넘기면 LOG URL이 통계표 페이지 `https://kosis.kr/statHtml/statHtml.do?orgId=..&tblId=..`가 된다. 이것을 `url`로 쓴다.
- `location`: `KOSIS <통계표명>(<TBL_ID>), 항목 <ITM_NM>, 분류 <C1_NM>, 시점 <PRD_DE>`, 단위는 `UNIT_NM`
- 키 없을 때: `https://kosis.kr` 통계표 페이지를 WebFetch.

## 5. SEC EDGAR (`SEC_USER_AGENT`: 키 없음, 이름+이메일)

SEC는 요청마다 연락처를 요구한다. `SEC_USER_AGENT`가 없으면 **연락처를 지어내지 말고** 사용자에게 설정을 요청한다.

```bash
python3 $F sec ticker AAPL                                                   # → CIK 10자리
python3 $F sec submissions/CIK0000320193.json --out sub.json                  # 공시 목록
python3 $F sec api/xbrl/companyconcept/CIK0000320193/us-gaap/Revenues.json    # 계정 하나
python3 $F sec api/xbrl/companyfacts/CIK0000320193.json --out facts.json      # 전체 XBRL (큼)
```
- XBRL 값은 `form`(10-K), `fp`(FY), `fy`, `end`, 단위(USD)를 확인하고, 같은 기간이 여러 번 나오면 가장 최근 `filed`를 쓴다.
- 매출 계정명이 회사마다 다르다: `Revenues`, `RevenueFromContractWithCustomerExcludingAssessedTax`, `SalesRevenueNet`를 차례로 확인한다.
- `url`: 공시 문서 `https://www.sec.gov/Archives/edgar/data/<CIK 앞 0 제거>/<accn 하이픈 제거>/`
- `location`: `<form> FY<fy> (accn <accn>), XBRL <계정명>, 기간 종료 <end>`
- 연락처가 없을 때: `https://www.sec.gov` 공시 원문(10-K)을 WebFetch.

## 6. FRED (`FRED_API_KEY`)

```bash
python3 $F fred series/search search_text="real gdp" limit=10      # 시리즈 찾기
python3 $F fred series series_id=GDPC1                              # 메타데이터: 단위, 빈도, 계절조정, last_updated
python3 $F fred series/observations series_id=GDPC1 observation_start=2020-01-01
```
- 빈도 변환: `frequency=a aggregation_method=avg` (연평균), 단위 변환: `units=pch` (전기 대비 %), `pc1` (전년 대비 %)
- 관측값 `"."`은 결측치다. 0으로 쓰지 않는다.
- `url`: `https://fred.stlouisfed.org/series/<series_id>`, `published`: 메타데이터의 `last_updated` 날짜
- FRED는 재게시처다. 원 출처(BEA, BLS, Fed 등)를 series 메타데이터의 `notes`나 시리즈 페이지에서 확인해 `note`에 적는다.
- `location`: `FRED <series_id> "<title>", <units>, <frequency>, <seasonal_adjustment>, 관측 <date>`

## 7. Google Drive: 내부 자료 (보조)

- 이전 리서치 파일, 팀 자료에서 같은 주제를 찾을 때 사용한다 (search_files → read_file_content).
- 내부 자료의 수치도 **원 출처를 찾아가 확인**한다. 원 출처를 확인할 수 없으면 등급 C로 기록하고 `note`에 "내부 자료 인용, 원출처 미확인"이라 적는다.
- `url`에는 Drive 파일 링크를 적는다.

## 8. Slack: 사용자가 요청할 때만

팀 채널의 맥락(매니저 요청 배경 등)을 확인할 때만 읽는다. 메시지를 보내지 않는다. Slack 내용은 수치 출처로 쓰지 않는다.

## 환율 (금액의 달러 환산)

`python3 $F fx KRW EUR JPY CNY` → 통화별 1달러당 환율과 기준일.
- 1순위: ECOS 731Y001 (서울 외환시장 매매기준율, 당일 고시). `ECOS_API_KEY` 필요.
- 대체: FRED DEXKOUS·DEXUSEU·DEXJPUS·DEXCHUS (Federal Reserve H.10, 1~2주 지연). 결과에 `same_day: false`.
- 로그: 출처 하나로 기록 (name "한국은행 ECOS", title "주요국 통화의 대원화환율 (731Y001)", location "<기준일> 매매기준율", grade A).
