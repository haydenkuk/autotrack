import datetime
import requests
from autotrack.weblib.browser import Browser, NotFoundElement
from autotrack.control_panel import vars

class Coupang(Browser):

    def get_status(self, status):
        statuses = vars.STATUSES
    
        for key, value in statuses.items():
            if key in status:
                return value
            
        return 'UNDEFINED'

    def get_courier(self, courier):
        couriers = vars.COURIERS

        return couriers.get(courier, 'Etc')

    def get_order(self, order_id):
        order = {'purchased_date': None, 'items': []}
        
        soup = self.get(f'https://mc.coupang.com/ssr/desktop/order/{order_id}')

        pass

    def get_delivery_details(self,item_id):
        pass

    def get_claim_details(self, item_id):
        pass