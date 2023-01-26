# -*- coding: utf-8 -*-

import datetime
import logging
import random
import re
import sys
import time
import traceback

import requests
from fuzzywuzzy import fuzz

from fetch_account.fetch_accounts import AccountFetch
from weblib.godomall import Godomall
from weblib.naver import Naver
from reports.sheet_record import send_google_sheet
from itertools import chain
from control_panel import vars

# Logging Configurations
logging.basicConfig(filename='logs/main_logs.log', level=logging.INFO, format='%(asctime)s:%(levelname)s:%(message)s')

def send_google_chat(message):
    headers = {'Content-Type': 'application/json; charset=UTF-8'}
    data = {'text': '{}'.format(message)}
    requests.post(vars.GOOGLE_CHAT_WEBHOOK, headers=headers, json=data)
    return None

def compare_url(url1, url2, regex, mall):
  if mall == 'naver':
    url1 = re.findall(regex, url1)
    url2 = re.findall(regex, url2)
    if len(url1) + len(url2) != 2:
      return False
    if url1[0] != url2[0]:
      return False
  elif mall == 'gmarket':
    url1 = re.findall(regex, url1)
    url2 = re.findall(regex, url2)
    if url1[0] != url2[0]:
      return False  
  
  return True

def process_orders(mall, accounts, regexp, type='international'):

  '''
  mall: mallkind parameter value for Godomall Query
  accounts: list of mall instances (object)
  regexp: regular expression to extract mall_order_id from url
  type: distinguish between international and domestic orders (default: international)
  '''

  gm = Godomall(vars.GODOMALL_ID, vars.GODOMALL_PW)
  orders = gm.get_all_items(mall, type)
  # Initialize Timer for Reporting
  start_time = datetime.datetime.now()
  report_interval = datetime.timedelta(minutes=vars.REPORT_INTERVAL)
  report_time = start_time

  # Order No. Alert
  type_kor = { 'international': '해외', 'domestic': '국내' }
  send_google_chat(f'{mall}에서 {len(orders)}건({type_kor[type]}) 처리 예정입니다.')

  report = {'not_found': [], 'no_match': [], 'invalid_status': [], 'update_fail': [], 'success': [], 'cancelled': []}
  order_cache = {}  # save orders as dictionary with mall_order_id as key.
  order_count = 0  # keep track of current order count.

  for order in orders:
    order_count += 1  # increment counter
    log = vars.LOG_OBJ
    # Report
    if datetime.datetime.now() > (report_time + report_interval):
      send_google_chat(f'지금까지 {len(orders)}건 중 {order_count}건을 (누적) 확인했습니다.')
      report_time = datetime.datetime.now()

    mall_order_id = order['mall_order_id']

    # Attempt to Retrieve Order Details from Cache (if exists)
    order_detail = order_cache.get(mall_order_id, None)

    # Retrieve Order Details from Source
    if order_detail is None:
      for account in accounts:
        try:
          time.sleep(round(random.random() + random.randint(0,1), 1))  # random sleep to avoid detection.
          print(f'finding....{mall_order_id} in {account.name}')
          order_detail = account.get_order(mall_order_id)
          order_detail['account'] = account.name
          order_cache[mall_order_id] = order_detail
          print(f'Found {mall_order_id} in {account.name}')
          # added by yun
          break
        except Exception as e:
          print(f'[{account.name}] {e}')
          pass
    
    # Check if Order Detail is Valid
    if order_detail is None:
      print('order_detail is None, not found')
      report['not_found'].append(f'{order["order_id"]} ({order["mall_order_id"]})')
      # added by yun
      logging.info('Item not found: order_id:{} - mall_order_id:{}'.format(order['order_id'], order['mall_order_id']))
    else:
      match = None
      items = order_detail['items']
      same_products = list(filter(lambda item: compare_url(item['url'], order['product_url'], regexp, mall=mall), items))
      if len(same_products) == 1:  # automatically match if there is only one product match
        match = same_products[0]
        print('match = same_products[0]', same_products[0])
      else:  # otherwise, need to compare and match options
        # Convert Option to tring
        gm_options = '/'.join(list(filter(lambda option: option != 'No Option', [order['option1'].strip(), order['option2'].strip()])))
        highest_score = 0
        # Start Matching (Levenshtein Distance Calculation)
        print('gm_options:', gm_options)
        for item in same_products:
          item_options = '/'.join([option.strip() for option in item['options']])
          ratio = fuzz.partial_ratio(gm_options.lower(), item_options.lower())
          print('item_options:', item_options)
          if ratio > highest_score:
            highest_score = ratio
            match = item
            print('match=item', gm_options, highest_score, match)

        
      print('is match None?', match)
      # Check if there is a match
      if match is None:
        report['no_match'].append(f'{order["order_id"]} ({order["mall_order_id"]})')
        # added by yun
        logging.info('Item not matched: order_id{} - mall_order_id{}'.format(order['order_id'], order['mall_order_id']))
      else:
        if match['status'] in vars.VALID_STATUS:
          account = list(filter(lambda account : account.name == order_detail['account'], accounts))[0]
          delivery_info = account.get_delivery_details(match['id'])
          
          result = gm.update_delivery_info(
            order['tracking_id'],
            order_detail['purchased_date'],
            delivery_info['tracking_no'],
            delivery_info['delivery_company']
          )

          print('result=gm.update_delivery_info: ', result)
          if result is True:
            report['success'].append(f'{order["order_id"]} ({order["mall_order_id"]})')
          else:
            report['update_fail'].append(f'{order["order_id"]} ({order["mall_order_id"]}|{order_detail["account"]})')
        elif match['status'] == 'CANCELLED/RETURN':
            report['cancelled'].append(f'{order["order_id"]}|{order["mall_order_id"]}|{order_detail["account"]}|{order["product_name"]}|')
        else:
          report['invalid_status'].append({match['status']: f'{order["order_id"]}|({order["mall_order_id"]}|{order_detail["account"]})'})
    
        
  

  # Full Report
  send_google_chat(f'총 {len(orders)}개의 송장입력건(상품 수)을 처리했고, 그 중 송장입력건 수 {len(report["success"])}건입니다.')
  error_type = {
    'not_found': '몰 주문 불러오기 실패는',
    'no_match': '매칭 실패는',
    'invalid_status': '배송 외 상태는',
    'update_fail': '송장번호를 찾았지만 고도몰에 업데이트 실패는 ',
    'cancelled': '취소된 주문은 '
  }

  for key, value in report.items():
    if len(value) > 0 and key != 'success':
      if key == 'invalid_status':
        invalids = report['invalid_status']
        uniq = list(set(chain.from_iterable(sub.keys() for sub in invalids)))
        output_dict = {}
        for key in uniq:
          output_dict[key] = 0
        for key in invalids:
          output_dict[key] += 1
        send_google_chat(f'{error_type[key]} {len(value)}건입니다.')
        send_google_chat(output_dict)
      else:
        send_google_chat(f'{error_type[key]} {len(value)}건입니다. 따로 확인 부탁드립니다.')
        send_google_chat(', '.join(value).rstrip(', '))

  return [report, len(report['success'])]


if __name__ == '__main__':
  send_google_chat('자동송장입력 프로세스를 시작합니다: naver, gmarket')
  num_success = 0
  num_process = 0
  try:
    accounts_fetched = AccountFetch()
    mall_regex = {
      'naver': r'\/([0-9]+)$',
      'gmarket': r'([0-9]+)'
    }
    
    for mall_key in accounts_fetched.accounts.keys():
      print('mall_key:', mall_key)
      for order_type in ['international', 'domestic']:
        report, success = process_orders(mall_key, accounts_fetched.accounts[mall_key], mall_regex[mall_key], order_type)
        num_success += success
        num_process += len(report)
    send_google_chat(f'총 송장확인 개수는 {num_process}건 입니다.')
    send_google_chat(f'총 송장입력 성공개수는 {num_success}건 입니다.')
    # send_google_sheet(mall_key, num_process, num_success)
  except Exception as e:
    print(traceback.format_exc())
    send_google_chat(f'에러 "{traceback.format_exc()}"가 발생했습니다. 확인 바랍니다.')