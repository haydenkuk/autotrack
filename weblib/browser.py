# -*- coding: utf-8 -*-
import time

import requests

import lxml
from bs4 import BeautifulSoup

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.keys import Keys
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from autotrack.control_panel import vars

class LoginError(Exception):
  pass

class ChromeError(Exception):
  pass

class NotFoundElement(Exception):
  pass


class Browser:

  def __init__(self, name, url, login_configs):
    self.name = name
    self.login_url = url
    self.login_configs = login_configs
    self.session = requests.Session()
    self.user_agent = 'mozilla/5.0 (windows nt 10.0; win64; x64) applewebkit/537.36 (khtml, like gecko) chrome/94.0.4606.61 safari/537.36'
    self.login()

  def get_status(self, status):

    statuses = vars.STATUSES
    statuses_sorted = {}
    
    for k in sorted(statuses, key=len, reverse=True):
      statuses_sorted[k] = statuses[k]
    for key, value in statuses_sorted.items():
      if key in status:
        return value
    
    return 'UNDEFINED'


  def get_courier(self, courier):

    couriers = vars.COURIERS
    
    return couriers.get(courier, 'Etc')


  def login(self):

    options = webdriver.ChromeOptions()
    options.add_argument('--headless')
    options.add_argument('--no-sandbox')
    options.add_argument('--single-process')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument(f'user-agent={self.user_agent}')

    service = Service(ChromeDriverManager().install())

    driver = webdriver.Chrome(service=service, options=options)

    # Navigate to Login URL
    driver.get(self.login_url)
    by_selector = {'id': By.ID,
    'class_name': By.CLASS_NAME,
    'xpath': By.XPATH,
    'css_selector': By.CSS_SELECTOR}

    for config in self.login_configs:
      if config['type'] == 'input':
        driver.execute_script(f'document.{config["selector"]}.value="{config["value"]}"')
      elif config['type'] == 'submit':
        select_by = by_selector[config['selector']]
        button = driver.find_element(select_by, config['selVal'])
        if config['method'] == 'click':
          button.click()
        elif config['method'] == 'return':
          button.send_keys(Keys.RETURN)
      
      time.sleep(0.5)  # slow down to prevent automation detection

    # Wait to be navigated to a different page
    for i in range(3):
      if self.login_url not in driver.current_url:
        break
      time.sleep(1)
    
    if self.login_url in driver.current_url:
      raise LoginError(f'Did not navigate out of login page: {self.login_url}.')

    # Set Cookies
    for cookie in driver.get_cookies():
      self.session.cookies.set(cookie['name'], cookie['value'])


  def get(self, url):

    headers = {'User-Agent': self.user_agent}

    soup = None
    for i in range(3):
      try:

        response = self.session.get(url, headers=headers)
        
        if self.login_url in response.url:
          self.login()

        soup = BeautifulSoup(response.content, 'lxml')
      
        if soup is None:
          raise ChromeError(f'Unable to get webpage: "{url}".')
      except:
        pass
    
    return soup
