# Autotrack (Refactored)
## About Autotrack
Autotrack is a simple webscraping solution built to server the following functions:
1. Collect list of order items that requires its "tracking data" to be inputted.
2. Locate & scrape relevant information from its mall
3. Register tracking data to Godomall.

## Running Autotrack
> Run "main.py" after entering Bringko's Godomall Account & Google Chat Webhook URL

## Directory
```
├── main.py
├── weblib
│   ├── __init__.py
│   ├── browser.py
│   ├── godomall.py
│   ├── naver.py
├── requirements.txt
├── README.md
```
### **main.py**
Core configurations, and main logic is in **main.py**.

### **weblib**
Shortened for **WEBLIB**rary, this directory houses various classes to access malls and Bringko's godomall.

- **browser.py** has the "Browser" class which is called by the "Naver" class. This classes initializes and handles authentication, and http requests.
- **naver.py** extends the "Browser" class with the function to call and parse orders
- **godomall.py** class to access Godomall

# How to Use Browser Class
## Browser
    demo = Browser(InstanceName, LOGIN_URL, Config)
    demo.login()  # login based on config
    demo.get('https://www.naver.com/shopping/order/1234')  # get requests with session cookies

### Config
    Config = [
      {'type': 'input', 'selector': 'getElementById("id")', 'value': 'account id here'},
      {'type': 'input', 'selector': 'getElementById("password")', 'value': 'account password here'},
      {'type': 'submit', 'selector': 'id', 'selVal': 'loginButton', 'value': 'click or return'},
    ]
The config for the browser is basically elements to append values to and finally a methods to submit the login form.
  