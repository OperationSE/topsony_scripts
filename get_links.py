#!/usr/bin/env python3

import requests
from bs4 import BeautifulSoup
import json
import hashlib

from helper import return_users

headers = {"user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"}
metadata = []

rq = requests.Session()
try:
    config = return_users("users.txt")[0]
except Exception as e:
    print(f"[!] Couldn't retrieve users from 'users.txt': {e}")
    exit()

def login():
    res = rq.post('https://www.topsony.com/forum/login.php?do=login', {
        'vb_login_username':        config['username'],
        'vb_login_password':        config['password'],
        'vb_login_md5password':     hashlib.md5(config['password'].encode()).hexdigest(),
        'vb_login_md5password_utf': hashlib.md5(config['password'].encode()).hexdigest(),

        'cookieuser': 1,
        'do': 'login',
        's': '',
        'securitytoken': 'guest'
    })
    if res.status_code == 200:
        print(f"[+] Successfully logged in as {config['username']}")

def get_metadata(body: str) -> dict:
    soup = BeautifulSoup(body, features="html.parser")
    breadcrumb = soup.find("div", attrs={"id": "breadcrumb", "class": "breadcrumb"})
    
    breadcrumb_list = []
    for link in breadcrumb.find_all("a"):
        url = link.get_text()
        if url != "": breadcrumb_list.append(url)

    ldm_fieldset = soup.find("fieldset", attrs={"class": "ldm_fieldset"})
    date_and_size = ldm_fieldset.get_text().strip()
    try:
        date, size = date_and_size.split()[0], float(date_and_size.split()[-2])
        unit = date_and_size.split()[-1]
    except:
        date, size = date_and_size.split()[0], float(0)
        unit = "N/A"
    download_link = soup.find("a", attrs={"title": "Left click: open entry/Right click: save entry"})
    link_id = download_link['href'].split("=")[-1]
    div_title = soup.find(id=f"linkbit_title{link_id}")
    title = div_title.get_text().strip()

    metadata = {
        "breadcrumb": breadcrumb_list, 
        "filename": title,
        "date": date,
        "size": [size, unit],
        "url": download_link['href'],
    }
    
    return metadata

print("[!] Link checker for TopSony\n")

def crawl_inner(url):
    res = rq.get(url, headers=headers)
    soup = BeautifulSoup(res.text, features="html.parser")
    folder_list = soup.find("table", attrs={"class": "ldm_table_fullwidth"})
    for link in folder_list.find_all("a"):
        url = link['href']
        if "catid" in url:
            if "linkid" in url:
                print(f"[+] Found new file link: {url}")
                get_metadata_from_link(url)
            else :
                print(f"[i] Found new folder: {url}")
                crawl_inner(url) 
            
            

def get_metadata_from_link(url):
    res = rq.get(url, headers=headers)
    if "does not exist" not in res.text and "Left click: open entry/Right click: save entry" in res.text: 
        metadata.append(get_metadata(res.text))

json_and_links = [
        ["topsony_downloads.json", "https://www.topsony.com/forum/local_links.php?catid=0"]
]

for json_file, link in json_and_links:
    try:
        metadata = []
        login()
        crawl_inner(link)
        with open(json_file, "w") as f:
            json.dump(metadata, f)    
    except:
        with open(json_file, "w") as f:
            json.dump(metadata, f)
