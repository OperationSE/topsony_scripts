#!/usr/bin/env python3

import json
import hashlib
import os 
import pathlib
import argparse as ap
import requests
from user_agent import generate_user_agent
from datetime import datetime
from bs4 import BeautifulSoup
from time import sleep

from helper import return_users

parser = ap.ArgumentParser()
parser.add_argument("-f", "--file")
parser.add_argument("-p", "--download_path")
parser.add_argument("-q", "--quota", help="check daily quota on accounts", action='store_true')
parser.add_argument("-u", "--users", help="text file containg users in <user>:<password> format, one line per user", default="users.txt")
args = parser.parse_args()

headers = {"user-agent": generate_user_agent(os=('mac', 'linux'))}
progress = []

session = requests.Session()
ids = return_users(args.users)

def login(identifiers: dict):
    res = session.get("https://www.topsony.com/forum/forum.php")
    soup = BeautifulSoup(res.text, 'html.parser')
    sectoken_field = soup.find("input", attrs={'type': 'hidden', 'name': 'securitytoken'})
    sectoken = sectoken_field['value']

    print(f"[i] Logging in, security token: {sectoken}")
    res = session.post('https://www.topsony.com/forum/login.php?do=login', {
        'vb_login_username':        identifiers['username'],
        'vb_login_password_hint':   'Password',
        'vb_login_password':        '',
        's':                        '',
        'securitytoken':            sectoken,
        'vb_login_md5password':     hashlib.md5(identifiers['password'].encode()).hexdigest(),
        'vb_login_md5password_utf': hashlib.md5(identifiers['password'].encode()).hexdigest(),
        'do': 'login',
    }, headers=headers)
    
    if res.status_code == 200:
        print(f"[+] Successfully logged in as {identifiers['username']}") 

def logout():
    res = session.get("https://www.topsony.com/forum/login.php?do=logout")
    if res.status_code == 200:
        print("[+] Successfully logged out from account")
    headers['user-agent'] = generate_user_agent(os=('mac', 'linux'))

def create_download_path(f: dict) -> str:
    download_path_relative = "/".join(f['breadcrumb'][1:])
    path = os.path.join(args.download_path, download_path_relative)
    if not pathlib.Path(path).exists():
        os.makedirs(path)
    return path

def download_file(url: str, destination: str):
    print("[+] Downloading file..")
    res = session.get(url, headers=headers)
    filename = res.headers["Content-disposition"].split(';')[1].split('=')[1] 
    download_path = os.path.join(destination, filename)
    with open(download_path, 'wb') as f:
        f.write(res.content)
    print(f"  File \"{filename}\" downloaded")
     
def filename_exists(folder_path, filename_without_extension):
    # List all files in the specified folder
    files = os.listdir(folder_path)
    
    # Check if any file matches the given filename without its extension
    for file in files:
        if os.path.splitext(file)[0] == filename_without_extension:
            return True
    return False

def size_in_mb(size_l: list) -> float:
    size, unit = size_l
    match unit:
        case "Mbytes":
            size = size
        case "Kbytes":
            size = size / 1000
        case "bytes":
            size =  size / 1000 / 1000
        case "_":
            size = size
        
    return round(size, 3)

def get_current_quota() -> float:
    res = session.get("https://www.topsony.com/forum/local_links.php", headers=headers)
    soup = BeautifulSoup(res.text, features="html.parser")
    div = soup.find_all("div", attrs={"align": "right"})[1]
    allowance_list = div.get_text().split("/")[1].split()[:2]
    allowance_list[0] = float(allowance_list[0])
    allowance = 600 - size_in_mb(allowance_list)
    print(f"[i] Current quota: {allowance} MB left")
    return allowance

# Quota check
if args.quota :
    for logs in ids:
        login(logs)
        get_current_quota()
        logout()
        sleep(1)
    exit()

def save_progress():
    print(f"[i] Saving progress to {args.file}")
    with open(args.file, "w") as f:
        json.dump(files, f)

try:
    with open(args.file, "r") as f:
        files = json.load(f)
except:
    print("[x] Couldn't find file, exiting")
    exit()

try:
    already_dl_nb = 0
    print(f"[!] TopSony Scraper @ {datetime.now()}")
    for logs in ids:
        login(logs)
        quota = get_current_quota()
        for f in files: 
            if 'downloaded' not in f.keys():
                if quota + size_in_mb(f['size']) >= 600:
                    print(f"[!] Current daily quota reached")
                    break
                dl_path = create_download_path(f)
                download_file(f['url'], dl_path)
                f['downloaded'] = True
                quota = get_current_quota()
        logout()
        sleep(2)            
    save_progress()
                
except Exception as e:
     print(f"[x] An exception occured: {e}")
     save_progress()

