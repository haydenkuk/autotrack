# -*- coding: utf-8 -*-

import re
import datetime
import threading
from queue import Queue

import requests

import lxml
from bs4 import BeautifulSoup


# ERRORS
class LoginError(Exception):
  def __init__(self, message='Authentication Failed.'):
    self.message = message
    super().__init__(self.message)
  pass

class WebError(Exception):
  pass

class DataError(Exception):
  pass


# MAIN CLASS
class Godomall:
  def __init__(self, user_id, user_password):

    self.id = user_id
    self.pw = user_password

    self.items = []

    self.session = requests.Session()
    self.login()


  def login(self):
    login_form = { 'm_id': self.id, 'password': self.pw }
    login_response = self.session.post('https://bringko.com/shop/member/login_ok.php', data=login_form)
    response = login_response.text

    if '아이디 또는 비밀번호 오류' in response:
      raise LoginError('Invalid Username or Password.')
    elif '?' not in response:
      raise LoginError('Undocumented Error.')


  def get(self, url):
    for i in range(3):
      try:
        response = self.session.get(url)
        if response.ok:
          if "location.replace('../login/login.php')" in response.text:
            self.login()
          else:
            return BeautifulSoup(response.content, 'lxml')
        else:
          raise WebError(f'Request Failed for "{url}". Server Response: {response.status_code}.')
        raise LoginError()
      except:
        pass


  def get_items(self, page, mall='naver', domestic=False):
    url = f'https://bringko.com/shop/admin/order/bringko_shipping.php?mallkind={mall}&keykind=RD&page={page}'
    if domestic is True:
      url = f'https://bringko.com/shop/admin/order/bringko_kr.php?site={mall}&type=wait&page={page}'

    soup = self.get(url)
    print(url)
    pagination = soup.find('b', text=re.compile('^\[[0-9]+\]$')).text
    current_page = int(re.sub(r'[\[|\]]', '', pagination))

    if page != current_page:
      return []
    
    items = []
    rows = soup.find_all('tr', {'class': ['lists3', 'lists4']})
    for row in rows:
      columns = row.find_all('td')
      # Order Information
      order_info = columns[1].text.split('bringko')
      item_id = order_info[0]  # Lineitem ID
      order_id = item_id.split('-')[0]  # Order ID
      date = datetime.datetime.strptime(order_info[1], '%Y-%m-%d')  # Date

      product_url = columns[3].find('a', href=True)['href']  # product url

      # Get Product & Options
      product_info = columns[4].text.replace('\xa0', '')
      product_name = re.findall(r'상품명 : (.*?)\n*Color', product_info)[-1]
      option1 = re.findall(r'Color : (.*?)\n*Size', product_info)[-1]
      option2 = re.findall(r'Size : (.*)\n*', product_info)[-1]

      # Get Mall Order Info
      mall_info_raw = columns[2].get_text(separator='\n').strip()
      mall_info = re.sub(r'([\r\t]*)', '', mall_info_raw).replace('\n\n', '\n').split('\n')
      mall = mall_info[1]
      mall_order_id = mall_info[2].split('_')[-1]
      mall_order_id = re.sub(r'[^0-9]+', '', mall_order_id)

      # Get Shipping Input Info
      tracking_id = columns[8].get('id').replace('BK_', '')

      # Get Existing Input Data
      courier = None
      courier_select = columns[8].find('select', {'name': 'courier_{}'.format(tracking_id)})
      if courier_select.find('option', selected=True) is not None:
          courier = courier_select.find('option', selected=True).get('value')
      tracking_no = columns[8].find('input', {'id': 'tracking_no_{}'.format(tracking_id)}).get('value', None)

      if courier is None and len(tracking_no) == 0 and len(re.findall(r'[가-힣]|[ㄱ-ㅎ]|[ㅏ-ㅣ]', mall_order_id)) == 0:
        items.append({
          'order_id': order_id,
          'item_id': item_id,
          'date': date,
          'product_name': product_name,
          'product_url': product_url,
          'option1': option1,
          'option2': option2,
          'mall': mall,
          'mall_order_id': mall_order_id,
          'tracking_id': tracking_id,
          'courier': courier,
          'tracking_no': tracking_no,
          'domestic': domestic
        })

    return items


  def get_items_wrapper(self, queue, page, mall='naver', domestic=False):
    try:
      items = self.get_items(page, mall, domestic)
      queue.put(items)
    except:
      pass

  def get_all_items(self, mall, type='international', ppc=5):
    print('weblib/godomall.py/get_all_items/line143')
    self.items = []
    counter = 1
    items = []
    while True and counter <= 1000:
      item_queue = Queue()
      threads = [threading.Thread(target=self.get_items_wrapper, args=(item_queue, page, mall, type=='domestic')) for page in range(counter, counter + ppc)]
      for t in threads: t.start()
      for t in threads: t.join()

      break_flag = False
      for i in list(item_queue.queue):
        if len(i) == 0:
          break_flag = True
        for j in i:
          items.append(j)
      
      if break_flag is True:
        break
    
      counter += ppc  # increase counter

    self.items = items
    
    return items


  def update_delivery_info(self, tracking_id, purchased_date, tracking_no, company):
    print('update_deliverty_info:', tracking_id, purchased_date, tracking_no, company)
    match = list(filter(lambda x: x['tracking_id'] == tracking_id , self.items))
    if len(match) > 0:
      domestic = match[0]['domestic']
      url = 'https://bringko.com/shop/admin/order/bringko_shipping_proc.php?cnt=1'
      if domestic is True:
        url += '&ware=KR'

      url += '&sno={}'.format(tracking_id)
      url += '&BuyDate={}'.format(purchased_date.strftime('%Y-%m-%d'))
      url += '&courier={}'.format(company)
      url += '&tracking_no={}'.format(tracking_no)

      result = self.get(url).find('script').text.strip()
      if ('#ffffff' in result) or ('#eeeeee' in result):
        return True

      # raise WebError(f'Failed to Update Delivery Info for "BK_{tracking_id}".')
      return False

    else:

      print(DataError(f'Cannot find Order Item with Track ID "BK_{tracking_id}" in Cache.'))
