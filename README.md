# 『서역중화해동불조원류』 해동원류 법맥 네트워크 데이터 / Data on the Dharma Lineage Network

이 저장소는 『서역중화해동불조원류』 해동원류에 기록된 3,321명의 승려에 대한 노드와 엣지 데이터, 그리고 gephi로 출력한 네트워크 그래프 파일을 공유합니다.

This repository shares node and edge data for 3,321 monks recorded in the *Haedong-wonlyu*海東源流 section of the *Seoyeogjunghwa-haedongbuljowonlyu*西域中華海東佛祖源流(*The Origin of the Buddha Lineage in the Western Regions, China, and Korea*), along with network graph files exported via Gephi.

---

## 📁 파일 구성 / File Structure

| 파일명 / Filename                     | 설명 / Description                                                                                          |
|---------------------------------------|-------------------------------------------------------------------------------------------------------------|
| `서역중화해동불조원류-해동원류-Node.csv`     | 해동원류에 기록된 노드(승려)에 대한 CSV 형태의 데이터 테이블 / A CSV data table of nodes (monks) recorded in the *Haedong-wonlyu*.   |
| `서역중화해동불조원류-해동원류-Edge.csv`     | 노드 간 법맥 관계를 'hasDisciple'로 매개한 데이터 테이블 / A CSV data table connecting nodes through the relationship 'hasDisciple' to represent dharma lineages.    |
| `서역중화해동불조원류-해동원류.gephi`    | 노드와 엣지를 Gephi를 통해 출력한 네트워크 그래프 파일 / A network graph file of nodes and edges created and exported using Gephi.                                         |
| `교정기록-2026-12-25.csv` | 2026년 12월 교정에서 바뀐 항목마다 고치기 전과 후, 면수, 근거를 적은 표 / A log of every correction made in December 2026, with folio and evidence. |
| `tools/build_site_data.py` | CSV의 오류를 검사하고 웹사이트용 `data.json`을 만드는 스크립트 / A script that checks the CSV files and builds `data.json` for the website. |

> `.gephi` 파일은 2026년 12월 교정 이전의 데이터입니다. 최신 내용은 두 CSV 파일을 보시기 바랍니다.
> *The `.gephi` file predates the December 2026 corrections. Please use the two CSV files for current data.*

## 🌐 데이터와 네트워크에 대하여 / About the Data and Network

### 데이터 활용 / Data Usage
- `서역중화해동불조원류-해동원류-Node.csv`와 `서역중화해동불조원류-해동원류-Edge.csv`는 인문학 및 불교학 관련 제반 연구에 자유롭게 활용·가공하실 수 있습니다.
- *The Node and Edge data files can be freely used and processed for various research purposes in the humanities and Buddhist studies.*

### Node.csv의 항목 / Columns in Node.csv

`Edge.csv`의 행은 원문에 실린 순서를 따릅니다. 알 수 없는 값은 비워 두었습니다.

| 항목 / Column | 설명 / Description |
|---|---|
| `id` | 한글 이름. 동명이인은 `_1`, `_2`로 구분 / Name in Hangul; homonyms are numbered |
| `hanzi` | 원문의 한자 이름 / Name as printed in the source |
| `birthDate`, `deathDate` | 생몰년월일 / Dates of birth and death |
| `originAnnotation`, `transAnnotation` | 원문의 협주와 그 번역 / Source annotation and its Korean translation |
| `note` | 이본 차이 등 비고 / Notes, including variant readings |
| `nodeId` | 바뀌지 않는 고유 번호. 이름이 고쳐져도 그대로이며 웹사이트 주소에 쓰임 / Permanent number, also used in website links |
| `school` | 원문의 문파 제목에 따른 소속. 자신이나 가장 가까운 윗대 가운데 문파 제목이 있는 승려를 따름 / Branch, taken from the nearest master (or the monk) with a branch heading in the source |
| `generation`, `generationBase` | 청허 휴정 또는 부휴 선수에서 몇 번째 대인지(제자가 1). 법맥을 따라 계산한 값 / Generations below Cheongheo or Buhyu (a direct disciple is 1), computed from the lineage |
| `folio` | 제자로 처음 이름이 실린 면 / Folio where the monk is first listed |
| `imageNo` | 그 면이 있는 동국대Ⓐ [뷰어](https://kabc.dongguk.edu/viewer/view?itemId=ABC_NC&dataId=ABC_NC_08185_0001)의 이미지 번호. b면은 장 번호에 2를, a면은 1을 더한 값(43b는 `0045`) / Image number of that folio in the Dongguk University viewer |
| `order` | 나중에 추가된 승려가 형제 제자 사이에서 놓일 자리 / Position among fellow disciples, for monks added later |
| `authorityId` | [DILA 인명 전거](https://authority.dila.edu.tw/person/) 번호 / Identifier in the DILA person authority database |
| `authorityMatch` | `confirmed`는 이름이 같고 DILA가 적은 스승(또는 약력)도 맞는 경우, `candidate`는 이름만 같거나 스승 표기가 많이 다른 경우 / `confirmed`: the name and the master (or biography) both agree; `candidate`: only the name agrees |
| `oldLabel` | 고치기 전의 `id`. 여럿이면 `\|`로 구분 / Earlier `id` values, separated by `\|` |

이체자와 한 글자 차이는 같은 이름으로 보고 DILA와 비교했습니다.

두 스승 아래에 실린 승려(포허 담수, 취현, 정영 행습)의 `school`, `generation`, `folio`는 먼저 실린 쪽을 따릅니다.

### 데이터를 고칠 때 / Editing the Data

1. 두 CSV 파일을 고칩니다. `id`를 바꾸면 `Edge.csv`의 이름도 함께 바꾸고, `nodeId`는 그대로 둡니다. 새 승려에게는 가장 큰 번호의 다음 번호를 줍니다.
2. `python3 tools/build_site_data.py --check`로 오류를 검사합니다.
3. `python3 tools/build_site_data.py <기존 data.json> <새 data.json>`으로 웹사이트용 파일을 만들어 [DharmaLineage](https://github.com/2hixun/DharmaLineage) 저장소에 올립니다.

*Edit the two CSV files, run the check, then build a new `data.json` for the website repository.*

### 2026년 12월 교정의 범위 / Scope of the December 2026 Corrections

- 9b부터 86b까지 모든 면을 저본인 동국대Ⓐ(김자현본), 규장각Ⓑ(가람본) 이미지와 비교했습니다. 규장각Ⓑ에서 손으로 쓴 보충지로 바뀐 77면과 읽기 어려운 글자는 규장각Ⓐ(古1723-1)도 함께 보았습니다.
- 판독이 확실하지 않아 그대로 둔 글자: 43a 靈雲桂玧, 49b 睿彬, 66a 入影震元, 77b 蓮坡有岸.
- 동국대Ⓐ에 누군가 손으로 더 적은 이름과 계보는 데이터에 넣지 않고 `교정기록`에 "손글씨(제외)"로 적었습니다.
- `교정기록`의 "글자 확인"은 의심스러워 다시 보았으나 고치지 않은 글자, "판독 보류"는 정하지 못한 글자입니다.

*All folios from 9b to 86b were compared with images of the base text (Dongguk Ⓐ) and Kyujanggak Ⓑ. Handwritten additions in Dongguk Ⓐ are left out of the data and listed in the correction log.*

### 시각화 웹사이트 / Visualization Website
- `서역중화해동불조원류-해동원류.gephi`는 승려 검색 및 법사(法師)-법제(法弟) 관계 탐색이 가능한 [웹사이트](https://2hixun.github.io/DharmaLineage/)로 발행하였습니다.
- *A website is published  based on the Gephi file, where users can search for specific monks and explore Master-Disciple relationships.*

### 업데이트 계획 / Update Plan
- 본 데이터는 오탈자 수정 및 생몰년 부기 등을 위해 지속적으로 업데이트됩니다.
- *This data is continuously updated to correct typographical errors and add supplementary information, such as birth and death dates.*

## 📄 작업 과정에 대한 세부 내용 / Detailed Work Process
- 해당 네트워크 설계의 작업 과정(이본 검토, 데이터 편찬, 그래프 출력 등)에 대한 세부 내용은 [「조선 후기 법맥 네트워크 설계」](https://journal.kabs.re.kr/media/sites/ksbs/2026-086-00/N0060860012/N0060860012.pdf)를 참조하여 주시기 바랍니다.
- *For detailed information on the network design process (including the review of variant editions, data compilation, and graph generation), please refer to "Design of a Dharma Lineage Network for Late Joseon Monks".*

