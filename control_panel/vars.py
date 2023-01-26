# LOGISTICS CONFIGURATIONS
STATUSES = {
    '오늘도착예정': 'ARRIVING_SOON',
    '배송완료대기': 'ARRIVED',
    '상품준비중': 'PREPARATION',
    '배송준비중': 'PREPARATION',
    '주문제작중': 'PREPARATION',
    '구매확정': 'FULFILLED',
    '발송지연': 'SHIPPING DELAY',
    '결제완료': 'PAID',
    '배송시작': 'DISPATCHED',
    '배송완료': 'ARRIVED',
    '취소완료': 'CANCELLED/RETURN',
    '배송중': 'DISPATCHED',
    '배송': 'DISPATCHED',
    '상품': 'PREPARATION',
    '결제': 'PAID',
    '교환': 'EXCHANGE',
    '취소': 'CANCELLED/RETURN',
    '환불': 'CANCELLED/RETURN',
    '반품': 'CANCELLED/RETURN'
}

VALID_STATUS = [
          'DISPATCHED',
          'FULFILLED',
          'ARRIVED',
          'ARRIVING_SOON'
]

COURIERS = {
      'CJ대한통운': 'CJ logistics',
      '롯데택배': 'Lotte',
      '한진택배': 'Hanjin',
      '로젠택배': 'Logen',
      '경동택배': 'Kdexp',
      '우체국택배': 'ePost',
      'GSPostbox택배': 'Etc',
      'CJ 대한통운': 'CJ logistics',
      '로켓배송': 'Coupang',
      '대한통운': 'CJ logistics',
      'CJ택배': 'CJ logistics',
      '자체배송': 'Etc',
      '기타': 'Etc'
}

MALL_REGEX = {
      'naver': r'\/([0-9]+)$',
      'gmarket': r'([0-9]+)',
      'lotteon': r'',
      'musinsa': r''
}

#LOGIN CONFIGURATIONS
GODOMALL_ID = 'yjg@bringko.com'
GODOMALL_PW = 'Accessgranted7&b'
GOOGLE_CHAT_WEBHOOK = 'https://chat.googleapis.com/v1/spaces/AAAA0PgwaTY/messages?key=AIzaSyDdI0hCZtE6vySjMm-WEfRq3CPzqKqqsHI&token=MoIznLCGNX9RsuUiWxC31elX188J4uRImCOzfSAHcyU%3D'
REPORT_INTERVAL = 15  # minutes

NAVER_ACCOUNTS = [
            {'id': 'bringtaehwan', 'pw': 'h4tFC7#pMTv7'},
            {'id': 'bringkophw', 'pw': '7emHMIm?WJ'},
            {'id': 'jonghchang1', 'pw': 'vC#HBSq021B'},
            {'id': 'kbj7585', 'pw': '73Ze6jEVj6#'}
]

GMARKET_ACCOUNTS = [
            {'id': 'bringko', 'pw': 'Z1uBJ2fkIsJ!'}
]

ELEVENTH_ACCOUNTS = [
    {'id': 'leodica', 'pw': '#PJP4aST8#X'},
    {'id': 'kbj7585', 'pw': 'sv4#ntFmgT4'}
]

LOTTEON_ACCOUNTS =[
    {'id': '', 'pw': ''}
]

COUPANG_ACCOUNTS =[
    {'id': '', 'pw': ''}
]

MUSINSA_ACCOUNTS = [
    {'id': '', 'pw': ''}
]

ACC = {}

# LOG CONFIGURATIONS
ERROR_TYPE = {
    'not_found': '몰 주문 불러오기 실패는',
    'no_match': '매칭 실패는',
    'invalid_status': '배송 외 상태는',
    'update_fail': '송장번호를 찾았지만 고도몰에 업데이트 실패는 ',
    'cancelled': '취소된 주문은 '
}

LOG_OBJ = {
    'status': '',
    'processed_date': '',
    'order_id': '',
    'item_id': '',
    'date': '',
    'product_name': '',
    'option1': '',
    'option2': '',
    'mall': '',
    'mall_order_id': '',
    'tracking_id': '',
    'tracking_no': ''
}

# Data headers
HEADER_ORDER = [
    'order_id',
    'item_id',
    'date',
    'product_name',
    'product_url',
    'option1',
    'option2',
    'mall',
    'mall_order_id',
    'tracking_id',
    'courier',
    'tracking_no',
    'domestic'
]
HEADER_ORDER_DETAIL = [
    'purchased_date',
    'items', # contains many items >> refer to HEADER_ITEM
    ''
]
HEADER_DELIVERY_STATUS = []
HEADER_MATCH = []
HEADER_ITEM = [
    'id',
    'title',
    'url',
    'options',
    'status',
    'account'
]