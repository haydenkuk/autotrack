import datetime
import random
import re
import time
from itertools import chain

import requests
from fuzzywuzzy import fuzz

from autotrack.control_panel import vars
from autotrack.weblib.godomall import Godomall

def send_google_chat(message):
    headers = {'Content-Type': 'application/json; charset=UTF-8'}
    data = {'text': '{}'.format(message)}
    requests.post(vars.GOOGLE_CHAT_WEBHOOK, headers=headers, json=data)
    return None

def compare_url(url1, url2, regex, mall):
  try:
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
  except:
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
  log_cancelled = []
  order_cache = {}  # save orders as dictionary with mall_order_id as key.
  order_count = 0  # keep track of current order count.

  for order in orders:
    order_count += 1  # increment counter
    delivery_info = ''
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
          order_detail = account.get_order(mall_order_id)
          order_detail['account'] = account.name
          order_cache[mall_order_id] = order_detail
          # added by yun
          break
        except Exception as e:
          # print(f'[{account.name}] {e}')
          pass
    # Check if Order Detail is Valid
    if order_detail is None:
      report['not_found'].append(f'{order["order_id"]} ({order["mall_order_id"]})')
      # added by yun
    else:
      match = None
      items = order_detail['items']
      
      same_products = list(filter(lambda item: compare_url(item['url'], order['product_url'], regexp, mall=mall), items))
      if len(same_products) == 1:  # automatically match if there is only one product match
        match = same_products[0]
      else:  # otherwise, need to compare and match options
        # Convert Option to tring
        gm_options = '/'.join(list(filter(lambda option: option != 'No Option', [order['option1'].strip(), order['option2'].strip()])))
        highest_score = 0
        # Start Matching (Levenshtein Distance Calculation)
        for item in same_products:
          item_options = '/'.join([option.strip() for option in item['options']])
          ratio = fuzz.partial_ratio(gm_options.lower(), item_options.lower())
          if ratio > highest_score:
            highest_score = ratio
            match = item
            
      # Check if there is a match
      if match is None:
        report['no_match'].append(f'{order["order_id"]} ({order["mall_order_id"]})')
        # added by yun
        # print('no_match:', order)
      else:
        if match['status'] in vars.VALID_STATUS:
          account = list(filter(lambda account : account.name == order_detail['account'], accounts))[0]
          delivery_info = account.get_delivery_details(match['id'])
          result = False
          if delivery_info['tracking_no'] != 'UNDEFINED' and delivery_info['tracking_no'] != '':
            result = gm.update_delivery_info(
              order['tracking_id'],
              order_detail['purchased_date'],
              delivery_info['tracking_no'],
              delivery_info['delivery_company']
            )

          if result is True:
            report['success'].append(f'{order["order_id"]} ({order["mall_order_id"]})')
          else:
            report['update_fail'].append(f'{order["order_id"]} ({order["mall_order_id"]}|{order_detail["account"]})')
        elif match['status'] == 'CANCELLED/RETURN':
            report['cancelled'].append(f'{order["order_id"]}|{order["mall_order_id"]}|{order_detail["account"]}|{order["product_name"]}|')
            pdate = str(order_detail['purchased_date']).split(' ')[0]
            print('put_date:', pdate)
            log_cancelled.append([order['order_id'], mall, order['mall_order_id'], order_detail['account'], order['product_name'], pdate])
            
        else:
          report['invalid_status'].append(f'{order["order_id"]}|({order["mall_order_id"]}|{order_detail["account"]})')
    

  # Full Report
  send_google_chat(f'총 {len(orders)}개의 송장입력건(상품 수)을 처리했고, 그 중 송장입력건 수 {len(report["success"])}건입니다.')
  # for key, value in report.items():
  #   if len(value) > 0 and key != 'success':
  #     send_google_chat(f'{vars.ERROR_TYPE[key]} {len(value)}건입니다. 따로 확인 부탁드립니다.')
  #     send_google_chat(', '.join(value).rstrip(', '))

  return [report, len(report['success']), log_cancelled]

def send_google_sheet(header, process, upload):

    data = {
        'header': header,
        'process_cnt': process,
        'upload_cnt': upload
    }

    headers = {'Content-Type': 'application/json; charset=UTF-8'}
    url = 'https://script.google.com/macros/s/AKfycbwEvRhIo5OsDmP8NOyVJ7sgbtZFBNinuX99XB5dF1wuUS2XyyCBAl4SNBEprHA_KFLm/exec'
    requests.post(url, headers=headers, json=data)

    return None

def send_cancelled_item(header, order_id, mall, mall_order_id, account, product_name, purchased_date):

  data = {
      'header': header,
      'order_id': order_id,
      'mall': mall,
      'mall_order_id': mall_order_id,
      'account': account,
      'product_name': product_name,
      'purchased_date': purchased_date
  }

  headers = {'Content-Type': 'application/json; charset=UTF-8'}
  url = 'https://script.google.com/macros/s/AKfycbwEvRhIo5OsDmP8NOyVJ7sgbtZFBNinuX99XB5dF1wuUS2XyyCBAl4SNBEprHA_KFLm/exec'
  requests.post(url, headers=headers, json=data)

  return None