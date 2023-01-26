from fetch_account.fetch_accounts import AccountFetch
from weblib.naver import Naver

def test():
    accounts = AccountFetch()
    accounts.get_naver_accounts()
    naver_account = accounts.accounts['naver'][0]
    order_num = '2023011387068941'
    order = naver_account.get_order(order_num)
    print(order)

def test_naver():
    test = Naver(
            'bringtaehwan',
            'https://nid.naver.com/nidlogin.login',
            [
                {'type': 'input', 'selector': 'getElementById("id")', 'value': 'bringtaehwan'},
                {'type': 'input', 'selector': 'getElementById("pw")', 'value': 'h4tFC7#pMTv7'},
                {'type': 'submit', 'selector': 'id', 'selVal': 'log.login', 'method': 'click'},
            ]
        )

    test.get_order('2023011662725471')

if __name__ == "__main__":
    test_naver()