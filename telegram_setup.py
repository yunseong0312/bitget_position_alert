#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
텔레그램 봇 설정 도우미 스크립트
- 텔레그램 봇 토큰 확인
- 채팅 ID 찾기 도구
"""

import os
import sys
import time
import json
import logging
import requests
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

def check_bot_token(token):
    """텔레그램 봇 토큰 유효성 검사"""
    try:
        url = f"https://api.telegram.org/bot{token}/getMe"
        response = requests.get(url)
        data = response.json()
        
        if data.get('ok'):
            bot_info = data['result']
            logger.info(f"봇 정보 확인됨: {bot_info['username']} (@{bot_info['username']})")
            return True, bot_info
        else:
            logger.error(f"봇 토큰 유효하지 않음: {data.get('description')}")
            return False, None
    except Exception as e:
        logger.error(f"봇 토큰 확인 중 오류 발생: {e}")
        return False, None

def get_update_listener(token):
    """텔레그램 업데이트를 수신하여 채팅 ID를 찾습니다."""
    offset = None
    
    while True:
        try:
            params = {'timeout': 30}
            if offset:
                params['offset'] = offset
                
            url = f"https://api.telegram.org/bot{token}/getUpdates"
            response = requests.get(url, params=params)
            data = response.json()
            
            if not data.get('ok'):
                logger.error(f"업데이트 수신 실패: {data.get('description')}")
                return
                
            updates = data.get('result', [])
            
            if updates:
                # 가장 최근 업데이트의 ID + 1을 새 오프셋으로 설정
                offset = max(update["update_id"] for update in updates) + 1
                
                for update in updates:
                    # 메시지 처리
                    if 'message' in update:
                        message = update['message']
                        chat_id = message['chat']['id']
                        username = message['from'].get('username', 'Unknown')
                        text = message.get('text', '')
                        
                        logger.info(f"메시지 수신: [{chat_id}] @{username}: {text}")
                        
                        # 사용자에게 채팅 ID 정보 전송
                        send_message(token, chat_id, 
                                    f"당신의 채팅 ID는 {chat_id}입니다.\n\n"
                                    f"이 값을 .env 파일의 TELEGRAM_CHAT_ID에 설정하세요.")
                        
            time.sleep(1)
            
        except KeyboardInterrupt:
            logger.info("사용자가 프로그램을 종료했습니다.")
            break
        except Exception as e:
            logger.error(f"업데이트 수신 중 오류 발생: {e}")
            time.sleep(5)

def send_message(token, chat_id, text):
    """텔레그램으로 메시지를 전송합니다."""
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        'chat_id': chat_id,
        'text': text
    }
    
    try:
        response = requests.post(url, data=payload)
        return response.json()
    except Exception as e:
        logger.error(f"메시지 전송 중 오류 발생: {e}")
        return None

def main():
    """메인 실행 함수"""
    # 환경 변수에서 토큰 가져오기
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    
    # 토큰이 없으면 사용자 입력 요청
    if not token:
        token = input("텔레그램 봇 토큰을 입력하세요: ")
        
    if not token:
        logger.error("토큰이 제공되지 않았습니다. 프로그램을 종료합니다.")
        sys.exit(1)
        
    # 토큰 유효성 검사
    valid, bot_info = check_bot_token(token)
    
    if not valid:
        logger.error("유효하지 않은 봇 토큰입니다. 프로그램을 종료합니다.")
        sys.exit(1)
        
    logger.info("봇 토큰이 유효합니다!")
    logger.info(f"봇 이름: {bot_info['first_name']}")
    logger.info(f"봇 사용자명: @{bot_info['username']}")
    
    print("\n" + "-"*50)
    print("채팅 ID를 얻기 위해 다음 단계를 따르세요:")
    print("1. 텔레그램에서 당신의 봇(@" + bot_info['username'] + ")과 대화를 시작하세요.")
    print("2. 봇에게 아무 메시지나 보내세요.")
    print("3. 프로그램이 자동으로 채팅 ID를 표시합니다.")
    print("4. 채팅 ID를 복사하여 .env 파일의 TELEGRAM_CHAT_ID 값으로 설정하세요.")
    print("-"*50 + "\n")
    
    print("메시지 수신 대기 중... (종료하려면 Ctrl+C를 누르세요)")
    
    # 업데이트 리스너 시작
    get_update_listener(token)

if __name__ == "__main__":
    main()