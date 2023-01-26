# -*- coding: utf-8 -*-

from fetch_account.fetch_accounts import AccountFetch
from bs4 import BeautifulSoup
import lxml
import re
from control_panel import vars

# all_accounts = AccountFetch()
# account = all_accounts.accounts['eleventh'][0]

# account.get_order(20221201572393475)

contents = open('page_source/eleventh_detail_page.html', encoding='utf-8').read()
soup = BeautifulSoup(contents, 'lxml')
orderitem = {}

# get orderitem_id
p_no = soup.find('p', {'class': 'ttl_cont'})
orderitem_id = p_no.text.replace('(주문번호', '').replace(')', '').strip()
print(orderitem_id)

# get purchased_date
div_info = soup.find('div', {'class': 'mytmall_tbl2'})
tb_info = div_info.find('table', recursive=False)
tbody_info = tb_info.find('tbody', recursive=False)
tr_info = tbody_info.find_all('tr', recursive=False)[3]
info = tr_info.text.strip().split(' ')[2].strip()
info = re.search(r'[0-9]*-[0-9]*-[0-9]*', info)
print(info.group(0))


tbody_all = soup.find_all('tbody')
tbody = tbody_all[1]
tr_all = tbody.find_all('tr')

for tr in tr_all:
    orderitem['id'] = ''
    orderitem['title'] = ''
    orderitem['options'] = ''
    orderitem['status'] = '' 
    


