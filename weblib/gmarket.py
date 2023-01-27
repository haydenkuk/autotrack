# -*- coding: utf-8 -*-
import datetime
import requests
from autotrack.weblib.browser import Browser, NotFoundElement
import re

class GMarket(Browser):

    def get_order(self, order_id):
        order = {'purchased_date': None, 'items': []}
        soup = self.get(f'https://myg.gmarket.co.kr/Contract/ContractDetail?cartNo={order_id}')

        top_info_box = soup.find('div', {'class': 'top'})
        if top_info_box is None:
            raise NotFoundElement(f'div[\'top\'] not found for order: "{order_id}".')

        ordered_date = top_info_box.find('span', {'class': 'tit_date'}).text.strip()
        ordered_date = ordered_date.replace('-', '.')
        order['purchased_date'] = datetime.datetime.strptime(ordered_date, '%Y.%m.%d')
        
        main_table = soup.find('table', {'class': 'b_table_grey'})
        if main_table is None:
            raise NotFoundElement(f'table[\'b_table_grey\'] not found for order: "{order_id}".')
        tbody = main_table.find('tbody')
        for row in tbody.find_all('tr', recursive=False):
            try:
                td_all = row.find_all('td', recursive=False)
                orderitem = {}
                # COLUMN 0 (ID)
                td_id = td_all[0]
                orderitem_id = td_id.text.strip().replace('카드전표', '').replace('\n', '')
                orderitem['id'] = orderitem_id

                # COLUMN 1 (PRODUCT)
                # Get title & URL 
                td_info = td_all[1]
                ul = td_info.find('ul')
                prod_li = ul.find_all('li')[1]
                li_link = prod_li.find('a', recursive=False)
                if li_link is not None:
                    orderitem['title'] = li_link.text.strip()
                    if li_link['href'] != "#":
                        prod_no = re.search(r'\'([0-9]*)\'', li_link['href']).group(1)
                        orderitem['url'] = f'http://www.gmarket.co.kr/challenge/neo_jaehu/jaehu_goods_gate.asp?goodscode={prod_no}&jaehuid=200001169'
                        print('orderitem[url]:', orderitem['url'])
                    else:
                        orderitem['url'] = ''
                # Get Options
                orderitem['options'] = []
                try:
                    li_option = ul.find('li', {'class': 'option'})
                    options_text = li_option.text.split(':')
                    for option_text in options_text:
                        orderitem['options'].append(option_text.strip())
                except:
                    pass


                # COLUMN 4 (STATUS)
                status_col = td_all[3]
                status = status_col.text.replace('배송추적', '')
                status = status.split('[')[0]
                status = status.strip()
                orderitem['status'] = self.get_status(status)
                print(orderitem)
                order['items'].append(orderitem)
            except:
                pass

        return order

    def get_delivery_details(self, item_id):

        output = {}

        delivery_status = 'UNDEFINED'
        location = 'UNDEFINED'
        delivery_company = 'UNDEFINED'
        tracking_no = 'UNDEFINED'

        try:
            soup = self.get(f'https://myg.gmarket.co.kr/Popup/TrackingView?contractNo={item_id}&DeliveryType=DELIVERY&isInternalizationDeliveryCompany=true&smileDelivery=N')
            print(f'https://myg.gmarket.co.kr/Popup/TrackingView?contractNo={item_id}&DeliveryType=DELIVERY&isInternalizationDeliveryCompany=true&smileDelivery=N')
            ol = soup.find('ol', {'class': 'list__tracking'})
            li_all = ol.find_all('li', recursive=False)            
            
            for li in li_all:
                # check_delivery status
                dl = li.find('dl')
                first_dd = dl.find('dd')
                status = dl.find('dt', {'class': 'list-item--title'}).text
                try:
                    check_date = first_dd.find('span', {'class': 'text__date'}).text
                except:
                    check_date = ''
                if len(check_date) != 0:
                    delivery_status = status
                
                # get location
                
                if status == '배송중':
                    try:
                        dd_all = dl.find_all('dd', recursive=False)
                        dd_last = dd_all[-1]
                        location = dd_last.find('span', {'class': 'text__location'}).text
                    except:
                        pass

                # get delivery_company
                # get tracking_no
                
                if status == '배송완료':
                    dd = dl.find('dd')
                    try:
                        info_text = dd.find('span', {'class': 'text__delivery-cooper'}).text.split(' ')
                        delivery_company = info_text[0].strip()
                        tracking_no = info_text[1].strip()
                        if delivery_status == '배송완료':
                            location = '인천시 계양구 평리길 84'
                    except:
                        pass
        except:
            pass

        output['delivery_status'] = self.get_status(delivery_status)
        output['location'] = location
        output['delivery_company'] = self.get_courier(delivery_company)
        output['tracking_no'] = tracking_no

        print('gmarket delivery', delivery_status, location, delivery_company, tracking_no)
        return output
            
            
    def get_claim_details(self, item_id):
        pass