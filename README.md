# AI 워크샵

## 1. 카카오톡 대화 기록

[카카오톡 대화 기록](kakao_chat.txt)은 친구 네 명이 3박 4일 부산 여행을 준비할 때부터 귀가 후 경비 정산을 논의할 때까지 나눈 가상의 단체 채팅입니다.

## 2. API 실습

저장소 루트에서 [실습 서버](exercises/02-api/api.py)를 실행합니다. Python 표준 라이브러리만 사용합니다.

```sh
python3 exercises/02-api/api.py
```

다른 터미널에서 API를 호출합니다.

```sh
curl -H 'Content-Type: application/json' \
  -d '{"action":"preview"}' \
  http://127.0.0.1:8000/api/run
```
