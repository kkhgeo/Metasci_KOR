# Metasci_KOR
한국어 학술·정책 글쓰기를 위한 Claude 스킬 모음


## 스킬

| 스킬 | 하는 일 | 버전 |
|---|---|---|
| [`meta-policy-korean`](skills/meta-policy-korean/SKILL.md) | 정책 보고서, 정책 브리프, 정책 논문을 쓴다. `outline.md`, 주제, 초고 가운데 하나를 받아 논증, 근거, 읽기 순으로 세 차례 고친다. | 2.0.0 |

## 설치

터미널에서 두 줄을 차례로 실행한다.

```
claude plugin marketplace add kkhgeo/Metasci_KOR
claude plugin install metasci-kor@metasci-kor
```

Claude Code를 새로 열고 "이 주제로 정책 보고서 써줘"처럼 말하거나, `/metasci-kor:meta-policy-korean`으로 직접 부른다.

## 업데이트

```
claude plugin marketplace update metasci-kor
claude plugin update metasci-kor@metasci-kor
```

실행한 뒤 Claude Code를 새로 연다.

## 스킬 추가

`skills/<스킬 이름>/SKILL.md`로 넣으면 플러그인이 자동으로 읽는다. 위의 스킬 표에도 한 줄을 더한다.
