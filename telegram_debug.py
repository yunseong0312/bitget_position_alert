#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
텔레그램 메시지 전송 디버깅 스크립트
- 텔레그램 봇 설정이 올바른지 테스트
- Render 환경에서 텔레그램 API 접근이 가능한지 테스트
"""

import os
import logging
import requests
import json
from flask import Flask, jsonify
from dotenv import load_dotenv

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

# 환경 변수 로드
load_dotenv()

# Flask 앱 초기화
app = Flask(__name__)

# 텔레그램 봇 설정
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')

def send_telegram_message(message):
    """텔레그램으로 메시지를 전송합니다."""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        logger.error("환경 변수 TELEGRAM_BOT_TOKEN 또는 TELEGRAM_CHAT_ID가 설정되지 않았습니다.")
        return False, "환경 변수가 설정되지 않았습니다."
        
    telegram_api_url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        'chat_id': TELEGRAM_CHAT_ID,
        'text': message,
        'parse_mode': 'Markdown'
    }
    
    logger.info(f"텔레그램 API 요청 URL: {telegram_api_url}")
    logger.info(f"전송할 메시지: {message}")
    
    try:
        response = requests.post(telegram_api_url, data=payload)
        response_data = response.json()
        
        logger.info(f"텔레그램 API 응답 상태 코드: {response.status_code}")
        logger.info(f"텔레그램 API 응답 데이터: {json.dumps(response_data, indent=2)}")
        
        if response.status_code == 200 and response_data.get('ok'):
            logger.info("텔레그램 메시지 전송 성공")
            return True, "메시지 전송 성공"
        else:
            logger.error(f"텔레그램 메시지 전송 실패: {response_data}")
            return False, f"메시지 전송 실패: {response_data}"
    except Exception as e:
        logger.error(f"텔레그램 API 요청 실패: {e}")
        return False, f"API 요청 실패: {str(e)}"

def check_telegram_bot():
    """텔레그램 봇 정보를 확인합니다."""
    if not TELEGRAM_BOT_TOKEN:
        logger.error("환경 변수 TELEGRAM_BOT_TOKEN이 설정되지 않았습니다.")
        return False, "봇 토큰이 설정되지 않았습니다."
        
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/getMe"
    
    try:
        response = requests.get(url)
        data = response.json()
        
        logger.info(f"봇 정보 API 응답: {json.dumps(data, indent=2)}")
        
        if data.get('ok'):
            bot_info = data['result']
            return True, bot_info
        else:
            return False, data.get('description', '알 수 없는 오류')
    except Exception as e:
        logger.error(f"봇 정보 확인 중 오류 발생: {e}")
        return False, str(e)

# 라우트 정의
@app.route('/')
def home():
    """홈페이지"""
    return "텔레그램 디버깅 서버가 실행 중입니다. /debug-telegram 엔드포인트로 테스트해보세요."

@app.route('/debug-telegram')
def debug_telegram():
    """텔레그램 메시지 전송 디버그"""
    # 환경 변수 확인
    env_status = {
        "TELEGRAM_BOT_TOKEN": "설정됨" if TELEGRAM_BOT_TOKEN else "설정되지 않음",
        "TELEGRAM_CHAT_ID": "설정됨" if TELEGRAM_CHAT_ID else "설정되지 않음",
        "TELEGRAM_BOT_TOKEN_LENGTH": len(TELEGRAM_BOT_TOKEN) if TELEGRAM_BOT_TOKEN else 0,
        "TELEGRAM_CHAT_ID_VALUE": TELEGRAM_CHAT_ID
    }
    
    # 봇 정보 확인
    bot_check_success, bot_info = check_telegram_bot()
    
    # 테스트 메시지 전송
    test_message = "🧪 *텔레그램 디버그 테스트* 🧪\n\n이 메시지가 보이면 텔레그램 봇 설정이 정상입니다."
    msg_success, msg_result = send_telegram_message(test_message)
    
    # 결과 반환
    result = {
        "환경_변수_상태": env_status,
        "봇_정보_확인": {
            "성공": bot_check_success,
            "결과": bot_info
        },
        "메시지_전송_테스트": {
            "성공": msg_success,
            "결과": msg_result
        }
    }
    
    return jsonify(result)

@app.route('/health')
def health():
    """헬스 체크 엔드포인트"""
    return jsonify({"status": "healthy"}), 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)