# Bitget 선물 포지션 알림 텔레그램 봇

Bitget 선물 거래소의 포지션 변경을 실시간으로 감지하여 텔레그램으로 알림을 보내는 봇입니다. Render 클라우드 서비스를 사용하여 24/7 실행 가능합니다.

## 기능

- Bitget API를 통한 선물 포지션 실시간 모니터링
- 새로운 포지션 진입 감지 및 알림
- 포지션 크기 변경 감지 및 알림
- 포지션 종료 감지 및 알림
- USD/KRW 환율 조회 및 원화 환산 금액 표시
- 텔레그램 봇을 통한 메시지 알림
- Flask 웹 서버 기반으로 클라우드 환경에서 24/7 실행 가능

## 필수 요구사항

- Python 3.7 이상
- Bitget 계정 및 API 키
- 텔레그램 봇 토큰
- Render 또는 유사한 클라우드 호스팅 서비스 계정

## 설치 방법

1. 리포지토리 클론:
```bash
git clone https://github.com/사용자명/bitget-position-alert-bot.git
cd bitget-position-alert-bot
```

2. 필요한 라이브러리 설치:
```bash
pip install -r requirements.txt
```

3. 환경 변수 설정:
`.env.example` 파일을 복사하여 `.env` 파일을 만들고 필요한 정보를 입력합니다:
```bash
cp .env.example .env
```
`.env` 파일을 편집하여 API 키와 텔레그램 토큰을 설정합니다.

## 사용 방법

### 로컬에서 실행하기

```bash
python bitget_position_alert_bot.py
```

### 텔레그램 봇 설정

텔레그램 봇을 설정하려면 다음 스크립트를 실행합니다:
```bash
python telegram_setup.py
```

안내에 따라 텔레그램 봇 토큰을 입력하고, 봇과 대화를 시작한 후 채팅 ID를 확인합니다.

### 클라우드에 배포하기

Render 클라우드 서비스를 사용한 배포 방법은 [render_setup_guide.md](render_setup_guide.md)를 참조하세요.

## 파일 구조

- `bitget_position_alert_bot.py`: 메인 봇 스크립트
- `telegram_setup.py`: 텔레그램 봇 설정 도우미 스크립트
- `requirements.txt`: 필요한 Python 라이브러리 목록
- `.env.example`: 환경 변수 예시 파일
- `bitget_api_setup_guide.md`: Bitget API 설정 가이드
- `telegram_bot_setup_guide.md`: 텔레그램 봇 설정 가이드
- `render_setup_guide.md`: Render 클라우드 배포 가이드

## API 설정 가이드

- [Bitget API 설정 가이드](bitget_api_setup_guide.md)
- [텔레그램 봇 설정 가이드](telegram_bot_setup_guide.md)

## 기여 방법

기여는 언제나 환영합니다. Pull Request를 통해 기능 개선이나 버그 수정을 제안할 수 있습니다.

## 라이선스

[MIT](LICENSE)

## 면책 조항

이 프로젝트는 교육 목적으로 제공되며, 실제 거래에 사용하기 전에 충분한 테스트를 진행하세요. 개발자는 이 소프트웨어 사용으로 인한 금전적 손실이나 기타 피해에 대해 책임을 지지 않습니다.