# -*- coding: utf-8 -*-

import datetime
import requests
from autotrack.weblib.browser import Browser, NotFoundElement
import re
import traceback

class Naver(Browser):

    def get_order(self, order_id):

        regex = r'[0-9]{10,}'

        order = {'purchased_date': None, 'items': []}

        soup = self.get(f'https://order.pay.naver.com/o/orderStatus/{order_id}')

        top_info_box = soup.find('span', {'class': 'date'})
        if top_info_box is None:
            raise NotFoundElement(f'ul[\'fl order_info2\'] not found for order: "{order_id}".')
        
        ordered_date = top_info_box.text.strip()
        ordered_date = datetime.datetime.strptime(ordered_date, '%Y.%m.%d')
        order['purchased_date'] = ordered_date
        print('ordered_date:', ordered_date)

        ul_order_list = soup.find_all('ul', {'class': 'order_list'})
        for ul in ul_order_list:
            li_all = ul.find_all('li', recursive=False)
            for li in li_all:
                # item_list.append(li)
                orderitem = {}
                orderitem['options'] = []
                title = ''
                options = []
                status = ''
                item_id = ''
                try:
                    div_prd_info = li.find('div').find('div')
                    link = div_prd_info.find('a')
                    if link is not None:
                        title = re.sub(r'\t', '', link.text.strip()).split('\n')[-1].strip()
                        orderitem['title'] = title
                        if link['href'] != '#':
                            orderitem['url'] = requests.get(link['href']).url
                        else:
                            orderitem['url'] = None
                    
                    options = div_prd_info.find('ul', {'class': 'option_list'})
                    try:
                        option_li = options.find('li')
                        options = option_li.text.split('/')
                        for option in options:
                            option = option.replace('옵션', '').strip()
                            orderitem['options'].append(option)
                    except:
                        pass
                    div_buttons = div_prd_info.find('div', {'class': 'button_status'})
                    buttons = div_buttons.find_all('div', {'class': 'button_inner'})
                    first_button = buttons[0]
                    a_tag = first_button.find('a')
                    a_text = a_tag.text
                    a_class = a_tag.get('class')[-1]
                    a_class = re.findall(regex, a_class)

                    item_id = a_class[1]
                    count_buttons = len(buttons)
                    if '취소정보' in first_button.text:
                        status = '취소'
                    else:
                        if count_buttons == 2:
                            status = '상품준비중'
                        elif count_buttons == 5:
                            status = '배송중'
                        elif count_buttons == 6:
                            status = '배송완료'
                    orderitem['status'] = self.get_status(status)
                    orderitem['id'] = item_id
                    order['items'].append(orderitem)

                except:
                    print(traceback.format_exc())
                    print(li)
        print(order)
        return order

    def get_delivery_details(self, item_id):

        soup = self.get(f'https://order.pay.naver.com/o/orderStatus/deliveryTracking/{item_id}/ORDER_DELIVERY/api')

        output = {}

        info_dict = {}
        info_items = soup.find_all('li', class_='info_item')
        for info_item in info_items:
            divs = info_item.find_all('div')
            if len(divs) != 0:
                for div in divs:
                    # Sometimes 배송기사 doesn't exist, and results in an empty div.
                    if div.find('strong') is not None:
                        item_title = div.find('strong', class_='item_title').text
                        item_value = div.find('span', class_='item_value').find(text=True, recursive=False).rstrip(' ').rstrip('\n')
                        info_dict[item_title] = item_value
            else:
                item_title = info_item.find('strong', class_='item_title').text
                item_value = info_item.find('span', class_='item_value').find(text=True, recursive=False).rstrip(' ').rstrip('\n')
                info_dict[item_title] = item_value

        try:
            delivery_status = soup.find('li', {'class': ['step_item', 'now']}).find('span', class_='state').text
            location = soup.find('li', {'class': ['step_item', 'now']}).find('span', class_='location').text.lstrip('\n').lstrip(' ').split('\n')[0]
            print('naver/get delivery_status and location success:', delivery_status, location)
        except:
            delivery_status = 'UNDEFINED'
            location = 'UNDEFINED'

        output['delivery_status'] = delivery_status
        output['location'] = location
        output['delivery_company'] = info_dict.get('배송업체', '')
        output['tracking_no'] = info_dict.get('송장번호', '')
        output['delivery_company'] = self.get_courier(output['delivery_company'])

        return output

    def get_claim_details(self, item_id):

        soup = self.get(f'https://order.pay.naver.com/claim/detail/{item_id}')
        
        output = {}

        # Check if information is loaded
        if soup.find('div', {'id': 'pop_content'}) is None:
            return None

        main_table = soup.find('table', {'class': 'tb_list3'})
        memo_table = main_table.find('tbody')
        rows = memo_table.find_all('td')

        output['reason'] = rows[0].text.strip()
        output['detail'] = rows[1].text.strip()

        return output