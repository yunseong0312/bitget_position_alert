#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Bitget 선물 포지션 알림 텔레그램 봇
- Bitget API를 사용하여 선물 포지션 정보를 가져옴
- 텔레그램 봇 API를 사용하여 알림 메시지 전송
- Render 웹 서비스에서 24/7 실행

작성자: Claude
날짜: 2025-05-14
"""

import os
import time
import json
import logging
import requests
import pytz
import ccxt
from datetime import datetime
from flask import Flask, request, jsonify
from dotenv import load_dotenv
import threading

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

# Bitget API 설정
BITGET_API_KEY = os.getenv('BITGET_API_KEY')
BITGET_API_SECRET = os.getenv('BITGET_API_SECRET')
BITGET_API_PASSWORD = os.getenv('BITGET_API_PASSWORD')

# 텔레그램 봇 설정
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')

# 한국 시간대
KST = pytz.timezone('Asia/Seoul')

# 이전 포지션 상태를 저장하는 변수
previous_positions = None

# Bitget API 클라이언트 초기화
bitget = ccxt.bitget({
    'apiKey': BITGET_API_KEY,
    'secret': BITGET_API_SECRET,
    'password': BITGET_API_PASSWORD,
    'options': {
        'defaultType': 'swap',
    }
})

def get_current_exchange_rate():
    """USD/KRW 환율 정보를 가져옵니다."""
    try:
        response = requests.get('https://api.exchangerate-api.com/v4/latest/USD')
        data = response.json()
        return data['rates']['KRW']
    except Exception as e:
        logger.error(f"환율 정보 조회 실패: {e}")
        # 실패 시 기본값 반환
        return 1350.0

def get_positions():
    """Bitget API를 통해 현재 포지션 정보를 가져옵니다."""
    max_retries = 3
    retry_delay = 2
    for attempt in range(max_retries):
        try:
            return bitget.fetch_positions()
        except Exception as e:
            logger.error(f"포지션 정보 조회 실패 (시도 {attempt+1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                time.sleep(retry_delay)
                retry_delay *= 2  # 지수 백오프
            else:
                logger.error("최대 재시도 횟수 초과, 포지션 정보 조회 실패")
                return []

def format_number(number, decimals=2):
    """숫자를 지정된 소수점 자리수로 포맷팅합니다."""
    return '{:,.{prec}f}'.format(number, prec=decimals)

##수정정
def send_telegram_message(message):
    """텔레그램으로 메시지를 전송합니다."""
    telegram_api_url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        'chat_id': TELEGRAM_CHAT_ID,
        'text': message,
        'parse_mode': 'Markdown'
    }
    
    max_retries = 3
    retry_delay = 2
    for attempt in range(max_retries):
        try:
            response = requests.post(telegram_api_url, data=payload)
            response_data = response.json()
            
            if response.status_code == 200 and response_data.get('ok'):
                logger.info("텔레그램 메시지 전송 성공")
                return True, "메시지 전송 성공"
            else:
                logger.error(f"텔레그램 메시지 전송 실패: {response_data}")
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                    retry_delay *= 2  # 지수 백오프
                else:
                    logger.error("최대 재시도 횟수 초과, 텔레그램 메시지 전송 실패")
                    return False, f"메시지 전송 실패: {response_data}"
        except Exception as e:
            logger.error(f"텔레그램 API 요청 실패 (시도 {attempt+1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                time.sleep(retry_delay)
                retry_delay *= 2  # 지수 백오프
            else:
                logger.error("최대 재시도 횟수 초과, 텔레그램 API 요청 실패")
                return False, f"API 요청 실패: {str(e)}"

def check_positions():
    """포지션 변화를 감지하고 알림을 전송합니다."""
    global previous_positions
    
    try:
        # 현재 포지션 정보 가져오기
        current_positions = get_positions()
        
        # 포지션이 없으면 처리하지 않음
        logger.info(f"현재 포지션 수: {len(current_positions)}")
        if not current_positions:
            logger.info("포지션 정보 없음")
            return
            
        # 활성화된 포지션 필터링 (사이즈가 0이 아닌 포지션)
        active_positions = [p for p in current_positions if float(p.get('contractSize', 0)) != 0]
        logger.info(f"활성 포지션 수: {len(active_positions)}")
        
        # 이전 포지션 정보가 없으면 현재 정보를 저장하고 종료
        if previous_positions is None:
            previous_positions = active_positions
            logger.info(f"초기 포지션 상태 저장됨: {len(active_positions)}개 포지션 감지")
            
            # 초기 포지션 정보 알림
            if active_positions:
                now = datetime.now(KST).strftime('%Y-%m-%d %H:%M:%S')
                exchange_rate = get_current_exchange_rate()
                
                initial_message = f"*🔍 현재 활성화된 포지션 정보 ({now} KST)*\n\n"
                
                for pos in active_positions:
                    symbol = pos.get('symbol', '알 수 없음')
                    side = "롱 🟢" if pos.get('side') == 'long' else "숏 🔴"
                    leverage = pos.get('leverage', 1)
                    entry_price = float(pos.get('entryPrice', 0))
                    contract_size = float(pos.get('contractSize', 0))
                    
                    # USD 금액을 KRW로 환산
                    position_value_usd = contract_size * entry_price
                    position_value_krw = position_value_usd * exchange_rate
                    
                    pos_message = (
                        f"*{symbol}* {side}\n"
                        f"레버리지: {leverage}x\n"
                        f"진입가: ${format_number(entry_price)}\n"
                        f"포지션 크기: {format_number(contract_size)}\n"
                        f"포지션 가치: ${format_number(position_value_usd)} (₩{format_number(position_value_krw)})\n\n"
                    )
                    
                    initial_message += pos_message
                
                send_telegram_message(initial_message)
            return
            
        # 이전 포지션과 현재 포지션 비교하여 변경점 파악
        previous_symbols = {p.get('symbol'): p for p in previous_positions}
        current_symbols = {p.get('symbol'): p for p in active_positions}
        
        # 새로운 포지션 또는 변경된 포지션 감지
        for symbol, current_pos in current_symbols.items():
            previous_pos = previous_symbols.get(symbol)
            
            # 새로운 포지션이거나 포지션 크기가 변경된 경우
            if previous_pos is None or float(previous_pos.get('contractSize', 0)) != float(current_pos.get('contractSize', 0)):
                now = datetime.now(KST).strftime('%Y-%m-%d %H:%M:%S')
                exchange_rate = get_current_exchange_rate()
                
                side = "롱 🟢" if current_pos.get('side') == 'long' else "숏 🔴"
                leverage = current_pos.get('leverage', 1)
                entry_price = float(current_pos.get('entryPrice', 0))
                contract_size = float(current_pos.get('contractSize', 0))
                
                # USD 금액을 KRW로 환산
                position_value_usd = contract_size * entry_price
                position_value_krw = position_value_usd * exchange_rate
                
                if previous_pos is None:
                    # 새로운 포지션
                    message = (
                        f"*🔔 새 포지션 진입 알림 ({now} KST)*\n\n"
                        f"*{symbol}* {side}\n"
                        f"레버리지: {leverage}x\n"
                        f"진입가: ${format_number(entry_price)}\n"
                        f"포지션 크기: {format_number(contract_size)}\n"
                        f"포지션 가치: ${format_number(position_value_usd)} (₩{format_number(position_value_krw)})"
                    )
                else:
                    # 기존 포지션 크기 변경
                    prev_size = float(previous_pos.get('contractSize', 0))
                    size_change = contract_size - prev_size
                    action = "증가" if size_change > 0 else "감소"
                    
                    message = (
                        f"*🔄 포지션 변경 알림 ({now} KST)*\n\n"
                        f"*{symbol}* {side}\n"
                        f"레버리지: {leverage}x\n"
                        f"진입가: ${format_number(entry_price)}\n"
                        f"포지션 크기: {format_number(contract_size)} ({action}: {format_number(abs(size_change))})\n"
                        f"포지션 가치: ${format_number(position_value_usd)} (₩{format_number(position_value_krw)})"
                    )
                
                send_telegram_message(message)
        
        # 종료된 포지션 감지
        for symbol, prev_pos in previous_symbols.items():
            if symbol not in current_symbols:
                now = datetime.now(KST).strftime('%Y-%m-%d %H:%M:%S')
                
                side = "롱 🟢" if prev_pos.get('side') == 'long' else "숏 🔴"
                
                message = (
                    f"*❌ 포지션 종료 알림 ({now} KST)*\n\n"
                    f"*{symbol}* {side} 포지션이 종료되었습니다."
                )
                
                send_telegram_message(message)
        
        # 현재 상태를 이전 상태로 업데이트
        previous_positions = active_positions
        
    except Exception as e:
        logger.error(f"포지션 확인 중 오류 발생: {e}")

def position_monitor_thread():
    logger.info("포지션 모니터링 스레드 시작")
    while True:
        try:
            check_positions()
            time.sleep(30)
        except Exception as e:
            logger.error(f"모니터링 스레드 오류: {e}")
            time.sleep(60)  # 오류 발생 시 1분 후 재시도

# Flask 라우트
@app.route('/')
def home():
    """홈페이지 - 봇 상태 확인용"""
    return "Bitget 선물 포지션 알림 봇이 실행 중입니다!"

@app.route('/webhook', methods=['POST'])
def webhook():
    """웹훅 엔드포인트 - 추후 확장성을 위해 추가"""
    try:
        data = request.json
        logger.info(f"웹훅 수신: {data}")
        # 웹훅 처리 로직 (필요시 추가)
        return jsonify({"status": "success"}), 200
    except Exception as e:
        logger.error(f"웹훅 처리 오류: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/check-now', methods=['GET'])
def check_now():
    """즉시 포지션 확인 엔드포인트"""
    try:
        check_positions()
        return jsonify({"status": "success", "message": "포지션 확인 완료"}), 200
    except Exception as e:
        logger.error(f"즉시 확인 오류: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/health')
def health():
    """헬스 체크 엔드포인트"""
    return jsonify({"status": "healthy", "timestamp": datetime.now().isoformat()}), 200

if __name__ == "__main__":
    # 시작 메시지 전송
    start_message = "🚀 *Bitget 선물 포지션 알림 봇이 시작되었습니다*\n\n" + \
                   "이제부터 포지션 변경 시 자동으로 알림을 전송합니다."
    send_telegram_message(start_message)
    
    # 포지션 모니터링 스레드 시작
    monitor_thread = threading.Thread(target=position_monitor_thread, daemon=True)
    monitor_thread.start()

    # bitget_position_alert_bot.py (기존 코드에 추가)
# bitget_position_alert_bot.py (기존 코드에 추가된 부분)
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
            return True, data['result']
        return False, data.get('description', '알 수 없는 오류')
    except Exception as e:
        logger.error(f"봇 정보 확인 중 오류 발생: {e}")
        return False, str(e)

@app.route('/debug-telegram')
def debug_telegram():
    """텔레그램 메시지 전송 디버그"""
    env_status = {
        "TELEGRAM_BOT_TOKEN": "설정됨" if TELEGRAM_BOT_TOKEN else "설정되지 않음",
        "TELEGRAM_CHAT_ID": "설정됨" if TELEGRAM_CHAT_ID else "설정되지 않음",
        "TELEGRAM_BOT_TOKEN_LENGTH": len(TELEGRAM_BOT_TOKEN) if TELEGRAM_BOT_TOKEN else 0,
        "TELEGRAM_CHAT_ID_VALUE": TELEGRAM_CHAT_ID
    }
    bot_check_success, bot_info = check_telegram_bot()
    test_message = "🧪 *텔레그램 디버그 테스트* 🧪\n\n이 메시지가 보이면 텔레그램 봇 설정이 정상입니다."
    msg_success, msg_result = send_telegram_message(test_message)
    result = {
        "환경_변수_상태": env_status,
        "봇_정보_확인": {"성공": bot_check_success, "결과": bot_info},
        "메시지_전송_테스트": {"성공": msg_success, "결과": msg_result}
    }
    return jsonify(result)
    
    # 포트 설정 (Render에서는 환경 변수에서 포트를 가져옴)
    port = int(os.environ.get("PORT", 8080))
    
    # Flask 앱 실행
    app.run(host='0.0.0.0', port=port)

@app.route('/test-positions', methods=['GET'])
def test_positions():
    try:
        positions = get_positions()
        return jsonify({
            "status": "success",
            "positions": positions,
            "count": len(positions)
        }), 200
    except Exception as e:
        logger.error(f"포지션 테스트 오류: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500
