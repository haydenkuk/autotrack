# -*- coding: utf-8 -*-
import logging
import traceback

from common import main_func
from control_panel import vars
from fetch_account.fetch_accounts import AccountFetch
import time
# Logging Configurations
logging.basicConfig(filename='logs/main_logs.log', level=logging.INFO, format='%(asctime)s:%(levelname)s:%(message)s')

if __name__ == '__main__':
  while True:
    main_func.send_google_chat('자동송장입력 프로세스를 시작합니다: naver, gmarket')
    list_cancelled = []
    num_success = 0
    num_process = 0
    try:
      accounts_fetched = AccountFetch()
      accounts_fetched.run()
      for mall_key in accounts_fetched.accounts.keys():
        print('mall_key:', mall_key)
        for order_type in ['international', 'domestic']:
          report, success, log_cancelled = main_func.process_orders(mall_key, accounts_fetched.accounts[mall_key], vars.MALL_REGEX[mall_key], order_type)
          num_success += success
          for key in report.keys():
            num_process += len(report[key])

          for item_cancelled in log_cancelled:
            print('item_cancelled:', item_cancelled)
            main_func.send_cancelled_item('log_cancelled', item_cancelled[0], item_cancelled[1], item_cancelled[2], item_cancelled[3], item_cancelled[4], item_cancelled[5])
      
      main_func.send_google_chat(f'총 송장확인 개수는 {num_process}건 입니다.')
      main_func.send_google_chat(f'총 송장입력 성공개수는 {num_success}건 입니다.')
      main_func.send_google_sheet('counter', num_process, num_success)
      time.sleep(21600)
    except Exception as e:
      print(traceback.format_exc())
      main_func.send_google_chat(f'에러 "{traceback.format_exc()}"가 발생했습니다. 확인 바랍니다.')