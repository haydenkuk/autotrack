# -*- coding: utf-8 -*-
from autotrack.control_panel import vars
from autotrack.weblib.eleventh import ElevenTh
from autotrack.weblib.gmarket import GMarket
from autotrack.weblib.lotteon import LotteOn
from autotrack.weblib.naver import Naver


class AccountFetch:

    def __init__(self):
        self.accounts = {}
        

    def run(self):
        self.get_naver_accounts()
        self.get_gmarket_accounts()
        # self.get_eleventh_accounts()
        # self.get_coupang_accounts()
        # self.get_lotteon_accounts()
    
    def get_naver_accounts(self):
        '''
        THIS IS WHERE YOU EDIT THE LOGIN INFORMATION
        FOR ACTIVE NAVER ACCOUNTS
        '''
        print('get_naver_accounts')
        accounts = []
        trigger = 0
        while trigger == 0:
            try:
                for account in vars.NAVER_ACCOUNTS:
                    accounts.append(
                        Naver(
                            account['id'],
                            'https://nid.naver.com/nidlogin.login',
                            [
                                {'type': 'input', 'selector': 'getElementById("id")', 'value': account['id']},
                                {'type': 'input', 'selector': 'getElementById("pw")', 'value': account['pw']},
                                {'type': 'submit', 'selector': 'id', 'selVal': 'log.login', 'method': 'click'},
                            ]
                        )
                    )
                self.accounts['naver'] = accounts
                trigger = 1
            except:
                pass
            

    def get_gmarket_accounts(self):
        print('get_gmarket_accounts')
        accounts = []
        trigger = 0

        while trigger == 0:
            try:
                for account in vars.GMARKET_ACCOUNTS:
                    accounts.append(
                        GMarket(
                            account['id'],
                            'https://signinssl.gmarket.co.kr/login/login?url=https://www.gmarket.co.kr/',
                            [
                                {'type': 'input', 'selector': 'getElementById("id")', 'value': account["id"]},
                                {'type': 'input', 'selector': 'getElementById("pwd")', 'value': account['pw']},
                                {'type': 'submit', 'selector': 'class_name', 'selVal': 'button_login', 'method': 'click'}
                            ]
                        )
                    )

                self.accounts['gmarket'] = accounts
                trigger = 1
            except:
                pass


    def get_coupang_accounts(self):
        accounts = []
        self.accounts['coupang'] = accounts

    def get_eleventh_accounts(self):
        print('get_eleventh_accounts')
        accounts = []

        for account in vars.ELEVENTH_ACCOUNTS:
            accounts.append(
                ElevenTh(
                    account['id'],
                    'https://login.11st.co.kr/auth/front/login.tmall',
                    [
                        {'type': 'input', 'selector': 'getElementById("loginName")', 'value': account["id"]},
                        {'type': 'input', 'selector': 'getElementById("passWord")', 'value': account["pw"]},
                        {'type': 'submit', 'selector': 'id', 'selVal': 'loginbutton', 'method': 'click'}
                    ]
                )
            )

        self.accounts['eleventh'] = accounts

    def get_lotteon_accounts(self):
        accounts = []
        for account in vars.LOTTEON_ACCOUNTS:
            accounts.append(
                LotteOn(
                    account['id'],
                    'https://www.lotteon.com/p/member/login/common?rtnUrl=https://www.lotteon.com/p/display/main/lotteon',
                    [
                        {'type': 'input', 'selector': 'getElementById("inId")', 'value': account['id']},
                        {'type': 'input', 'selector': 'getElementById("Password")', 'value': account['pw']},
                        {'type': 'submit', 'selector': 'class_name', 'selVal': 'hasBgColor bgColorRed util sizeFull alignLeft', 'method': 'click'}
                    ]
                )
            )