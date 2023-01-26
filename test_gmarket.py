# -*- coding: utf-8 -*-

from weblib.gmarket import GMarket
from fetch_account.fetch_accounts import AccountFetch
from bs4 import BeautifulSoup
import lxml
import re
from control_panel import vars

accountfetch = AccountFetch()
gmarket = accountfetch.accounts['gmarket']
details = gmarket[0].get_delivery_details(3858417993)
print(details)



# contents = open('page_source/gmarket_logis_source.html', encoding='utf-8').read().encode('utf-8', 'replace')
# soup = BeautifulSoup(contents, 'lxml')
# ol = soup.find('ol', {'class': 'list__tracking'})
# li_all = ol.find_all('li', recursive=False)
# delivery_status = 'UNDEFINED'
# location = 'UNDEFINED'
# delivery_company = 'UNDEFINED'
# tracking_no = 'UNDEFINED'
# output = {}
# for li in li_all:
#     # check_delivery status
#     dl = li.find('dl')
#     first_dd = dl.find('dd')
#     status = dl.find('dt', {'class': 'list-item--title'}).text
#     try:
#         check_date = first_dd.find('span', {'class': 'text__date'}).text
#     except:
#         check_date = ''
#     if len(check_date) != 0:
#         delivery_status = status
    
#     # get location
    
#     if status == '배송중':
#         try:
#             dd_all = dl.find_all('dd', recursive=False)
#             dd_last = dd_all[-1]
#             location = dd_last.find('span', {'class': 'text__location'}).text
#         except:
#             pass
#     # get delivery_company
#     # get tracking_no
    
#     if status == '배송완료':
#         dd = dl.find('dd')
#         try:
#             info_text = dd.find('span', {'class': 'text__delivery-cooper'}).text.split(' ')
#             delivery_company = info_text[0]
#             tracking_no = info_text[1]
#             if delivery_status == '배송완료':
#                 location = '인천시 계양구 평리길 84'
#         except:
#             pass

#     output['delivery_status'] = delivery_status
#     output['location'] = location
#     output['delivery_company'] = delivery_company
#     output['tracking_no'] = tracking_no

# print(output)

# print(output)
    
# all_accounts = AccountFetch()
# account = all_accounts.accounts['gmarket'][0]
# print(f'account: {account}')
# order_detail = account.get_order(5077702251)

# print(order_detail)

# soup = account.get('https://myg.gmarket.co.kr/Contract/ContractDetail?cartNo=5077702251')

# top_info_box = soup.find('div', {'class': 'top'})

# print(top_info_box)

# def get_status(status):

#     statuses = vars.STATUSES
#     statuses_sorted = {}
    
#     for k in sorted(statuses, key=len, reverse=True):
#       statuses_sorted[k] = statuses[k]
#     for key, value in statuses_sorted.items():
#       if key in status:
#         return value
    
#     return 'UNDEFINED'

# contents = open('page_source/gmarket_source2.html', encoding='utf-8').read().encode('utf-8', 'replace')
# soup = BeautifulSoup(contents, 'lxml')
# top_info_box = soup.find('div', {'class': 'top'})
# main_table = soup.find('table', {'class': 'b_table_grey'})
# tbody = main_table.find('tbody')
# order = []

# for row in tbody.find_all('tr', recursive=False):
#     try:
#         td_all = row.find_all('td', recursive=False)
#         orderitem = {}
#         # COLUMN 0 (ID)
#         td_id = td_all[0]
#         orderitem_id = td_id.text.strip().replace('카드전표', '').replace('\n', '')
#         orderitem['id'] = orderitem_id

#         # COLUMN 1 (PRODUCT)
#         # Get title & URL 
#         td_info = td_all[1]
#         ul = td_info.find('ul')
#         prod_li = ul.find_all('li')[1]
#         li_link = prod_li.find('a', recursive=False)
#         if li_link is not None:
#             orderitem['title'] = li_link.text.strip()
#             if li_link['href'] != "#":
#                 prod_no = re.search(r'\'([0-9]*)\'', li_link['href']).group(1)
#                 orderitem['url'] = f'http://item.gmarket.co.kr/detailview/item.asp?goodscode={prod_no}&jaehuid=200001169'
#             else:
#                 orderitem['url'] = ''
        
#         # Get Options
#         orderitem['options'] = []
#         try:
#             li_option = ul.find('li', {'class': 'option'})
#             options_text = li_option.text.split(':')
#             for option_text in options_text:
#                 orderitem['options'].append(option_text.strip())
#         except:
#             pass
#         # COLUMN 4 (STATUS)
#         status_col = td_all[3]
#         status = status_col.text.replace('배송추적', '')
#         status = status.split('[')[0]
#         status = status.strip()
#         orderitem['status'] = get_status(status)
#         print(status, orderitem['status'],len(status))
#         order.append(orderitem)
#     except:
#         pass
# print(order)

# print(get_status('배송준비중'))

