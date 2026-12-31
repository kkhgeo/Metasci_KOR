# Metasci_KOR
한국어 학술·정책 글쓰기를 위한 Claude 스킬 모음

## 스킬

| 스킬 | 하는 일 | 버전 |
|---|---|---|
| [`meta-writing-korean`](skills/meta-writing-korean/SKILL.md) | 논문, 보고서, 정책 글, 제안서처럼 전문적인 글을 새로 쓴다. 영어 글쓰기 스킬 `meta-writing-v2`의 지침을 그대로 따르되 처음부터 국문으로 쓰고, 관련된 실제 글에서 예시를 찾아 비교하고 조정한다. 계산이 필요할 때만 Python 3.8 이상을 쓴다. | 2.0.0 |
| [`meta-policy-korean`](skills/meta-policy-korean/SKILL.md) | 정책 보고서, 정책 브리프, 정책 논문을 쓴다. `outline.md`, 주제, 초고 가운데 하나를 받아 회차마다 새 검토자가 결점을 찾고 스크립트가 판을 기록하며, 최대 네 차례 고친다. Python 3.8 이상이 필요하다. | 2.1.0 |
| [`meta-clarity-korean`](skills/meta-clarity-korean/SKILL.md) | 이미 쓴 국문 원고를 교정한다. 독자가 멈추거나 잘못 읽을 곳만 고치고, 저자만 아는 내용은 묻는다. Python 3.8 이상이 필요하다. | 1.0.1 |
| [`extraction-style-korean`](skills/extraction-style-korean/SKILL.md) | 본보기로 삼을 한국어 보고서나 논문(PDF)에서 쓰는 말, 문장 끝, 연결 방식, 인용 방식을 세고 실제 문장과 함께 모은다. Python 3.9 이상, `kiwipiepy`, `pypdfium2`가 필요하다. | 1.0.0 |
| [`meta-styling-korean`](skills/meta-styling-korean/SKILL.md) | 초고를 본보기 글의 문체에 맞춘다. 본보기 글에 없는 표현을 찾고, 그 글들의 실제 문장을 근거로 고친다. 내용은 바꾸지 않는다. `extraction-style-korean`으로 모은 글이 있어야 한다. | 1.0.0 |

문체를 맞추려면 먼저 `extraction-style-korean`으로 본보기 글을 다섯 편 이상 모은다. 필요한 패키지는 한 번만 설치한다.

```
pip install kiwipiepy pypdfium2
```

모은 글과 문장은 저자의 컴퓨터에만 둔다. 이 저장소에는 넣지 않는다.

`meta-clarity-korean`은 고친 곳마다 저자의 KOR_V2 자료에서 비슷한 교정 사례를 찾아 붙인다. 이 자료는 저장소에 없다. 자료가
없으면 사례 없이 교정한다.

## 설치

터미널에서 두 줄을 차례로 실행한다.

```
claude plugin marketplace add kkhgeo/Metasci_KOR
claude plugin install metasci-kor@metasci-kor
```

Claude Code를 새로 열고 "이 주제로 정책 보고서 써줘"처럼 말하거나, `/metasci-kor:meta-writing-korean`, `/metasci-kor:meta-policy-korean`, `/metasci-kor:meta-clarity-korean`으로 직접 부른다.

METASCI 저장소에도 `meta-writing-korean`이라는 옛 스킬이 있다. 둘 다 설치했으면 `/metasci-kor:meta-writing-korean`으로 불러야 이 저장소의 것이 실행된다.

## 업데이트

```
claude plugin marketplace update metasci-kor
claude plugin update metasci-kor@metasci-kor
```

실행한 뒤 Claude Code를 새로 연다.

## 스킬 추가

`skills/<스킬 이름>/SKILL.md`로 넣으면 플러그인이 자동으로 읽는다. 위의 스킬 표에도 한 줄을 더한다.
