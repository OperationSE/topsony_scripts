#!/usr/bin/env python3
import json

with open("firmwares_links.json", 'r') as f: 
    whole_list = json.load(f)

with open("firmares_links_part1.json", 'r') as f: 
    partial_list = json.load(f)

for i, elem in enumerate(partial_list):
    if 'downloaded' in elem.keys():
        whole_list[i]['downloaded'] = True

with open("firmwares_links_completed.json", 'w') as f: 
    json.dump(whole_list, f)