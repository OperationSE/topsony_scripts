# TopSony scraping scripts

## What are these ?
These are scripts you can use to scrape TopSony yourself if needed

## What do they do ?
- `get_links.py`: Scrapes the whole website to gather all download links needed to download the files and stores them into a `.json file`
- `downloader.py`: Downloads the files in the previously scraped `.json` file
- `size_calculator.py`: Calculates the total size of the files indexed in a `.json` file
- `check_downloaded.py`: Checks how many files were downloaded if you provide a `.json` file and a folder (although the filenames are hardcoded)

## How do I use them ?
First, create a venv and install prerequisites
```
pip install -r requirements.txt
```

Then create a userlist with valid TopSony credentials called `users.txt` in this format
```
user:password
foo:bar
```

⚠️: I recommend using a VPN for that, and be careful some VPNs are banned and you won't be able to access the website

Once that's done start `get_links.py` to get all download links (this might take a few hours because there are lots of files on this forum)
When the `topsony_downloads.json` file is made, you should just be able to start `downloader.py` like that:

```
./downloader.py -f topsony_downloads.json -p /path/to/output_folder
```

As you know, this website has downloads quotas (600 MB/day for free acounts). The script is going to use all quota on all acounts listed in `users.txt`, so I suggest making the script launch every hour (through cron or systemd), because as soon as it can download files it will download them again. The first time the script ran was on a Debian server behind a VPN.

## What if I only want to download select categories and not everything ? 
See this bit of code in `get_links.py:90` ?

```py
json_and_links = [
        ["topsony_downloads.json", "https://www.topsony.com/forum/local_links.php?catid=0"]
]
```

Supply different names for the `.json` file and supply the link for the category you want to crawl, here's an example for "Firmware" and "Custom Files"
```py
json_and_links = [
        ["firmwares.json", "https://www.topsony.com/forum/local_links.php?catid=1"],
        ["custfiles.json", "https://www.topsony.com/forum/local_links.php?catid=225"],
]
```

And supply the file of your choice to the downloader.