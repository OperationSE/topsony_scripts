#!/usr/bin/env python3

import json
import argparse as ap

parser = ap.ArgumentParser()
parser.add_argument("file")
parser.add_argument("-r", "--raw", action='store_true')

args = parser.parse_args()

with open(args.file, "r") as f:
    patches = json.load(f)

nb_files = 0    
total_size_bytes = 0

total_dl_size = 0
nb_dl = 0

if args.raw:
    for patch in patches:
        if "downloaded" in patch.keys():
            print(patch['filename']) 
    exit()

for i, patch in enumerate(patches):
    size, unit = patch["size"]
    filename = patch["filename"]
    if "downloaded" in patch.keys():
        print(f"[+] {i} | {filename}, {size} {unit}")
        match unit:
            case "bytes":
                total_dl_size += size
            case "Kbytes":
                total_dl_size += size * 1000
            case "Mbytes":
                total_dl_size += size * 1000 * 1000
            case _:
                pass
        nb_dl += 1
        continue
    size, unit = patch["size"]
    filename = patch["filename"]
    match unit:
        case "bytes":
            total_size_bytes += size
        case "Kbytes":
            total_size_bytes += size * 1000
        case "Mbytes":
            total_size_bytes += size * 1000 * 1000
        case _:
            pass
    nb_files += 1

print(f"Nb files {nb_files}, Total remaining size in MB {round(total_size_bytes/1000/1000, 2)}")
print(f"Nb downloaded files {nb_dl}, Total downloaded size in MB {round(total_dl_size/1000/1000, 2)}")
