# -*- coding: utf-8 -*-
import datetime
import requests
from autotrack.weblib.browser import Browser, NotFoundElement
from bs4 import BeautifulSoup
import re
import lxml

class ElevenTh(Browser):
    
    def get_order(self, order_id):
        url = 'https://buy.11st.co.kr/my11st/order/BuyManager.tmall?method=getOrderDetailInfo'
        req = requests.post(url, data={'ordNo': order_id})
        soup = BeautifulSoup(req.content, 'lxml')
        print(soup.prettify())

    def get_delivery_status(self, item_id):
        pass