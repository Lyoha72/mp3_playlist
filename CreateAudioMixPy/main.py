"""
What does this app do:
1) enumerates all new audio books in zip format in the NewDownloads directory
2) reads all directory names (assumed to be unzipped audio books from previous output
3) checks all book names from step 2 against book names from step 1
4) move all matching books from step 3 into books library, delete from NewDownloads if the library already has that book
5) delete everything from the output directory preparing it for new content
6) unzip everything from NewDownloads into USB_output dir
7) enumerate everything in the MixInLibrary dir and randomize the results
8) go over all files in all dirs in the output dir and copy next file from randomized MixInLibrary with the
   same name, but ending with _.mp3
"""


import os
import shutil
from zipfile import ZipFile
import random


NEW_DOWNLOADS_DIR = r"C:\Users\lyoha\Downloads\Serega\NewDownloads" "\\"
BOOK_LIBRARY_DIR = r"C:\Users\lyoha\Downloads\Serega\BookLibrary" "\\"
USB_OUTPUT_DIR = r"C:\Users\lyoha\Downloads\Serega\USB_output" "\\"
MIX_IN_LIBRARY_DIR = r"C:\Users\lyoha\Downloads\Serega\MixInLibrary" "\\"

new_downloads = set()
mix_in_mp3s = []
mix_in_mp3s_size = 0
mix_in_mp3s_index = 0


def enumerateNewDownloads() :
    with os.scandir(NEW_DOWNLOADS_DIR) as entries:
        for entry in entries:
            if entry.name.endswith(".zip") :
                #print(f"NewDownloads book: {entry}")
                new_downloads.add(entry.name)
            else :
                print("wrong download format: {entry}")

def cleanOldContent():
    with os.scandir(USB_OUTPUT_DIR) as entries :
        for entry in entries:
            if entry.is_dir():
                #print(f"Found old book: {entry.name}")
                if entry.name + ".zip" in new_downloads :
                    #print(f"moving {entry.name + ".zip"} into {BOOK_LIBRARY_DIR}")
                    new_downloads.remove(entry.name + ".zip")
                    try:
                        old_book = NEW_DOWNLOADS_DIR + entry.name + ".zip"
                        os.rename(old_book, BOOK_LIBRARY_DIR + entry.name + ".zip")
                        shutil.rmtree(entry)
                    except FileExistsError:
                        os.remove(old_book)
                        shutil.rmtree(entry)
                    except Exception as e:
                        print(f"Failed moving/removing old books: {e}, exception type: {type(e)}")
                else :
                    print(f"old book: '{entry}' not found in NewDownloads, resolve this book manually, not deleting")
            else :
                os.remove(entry)

def extractNewDownloads() :
    for z in new_downloads :
        new_dir = USB_OUTPUT_DIR + z[:-4]
        os.makedirs(new_dir, exist_ok=True)
        with ZipFile(NEW_DOWNLOADS_DIR + z, 'r') as zip_obj:
            zip_obj.extractall(path=new_dir)

def enumerateMixInLibrary():
    global mix_in_mp3s_size

    for dirpath, dirnames, filenames in os.walk(MIX_IN_LIBRARY_DIR):
        for filename in filenames:
            full_filepath = os.path.join(dirpath, filename)
            #print(f"  Processing file: {full_filepath}")
            if filename.endswith(".mp3") :
                mix_in_mp3s.append(full_filepath)
            #else:
            #    print(filename)
    mix_in_mp3s_size = len(mix_in_mp3s)
    #print(f"audios num: {mix_in_mp3s_size}")
    random.shuffle(mix_in_mp3s)
    #print(mix_in_mp3s)

def mixInMusic():
    global mix_in_mp3s_size, mix_in_mp3s_index

    for dirpath, dirnames, filenames in os.walk(USB_OUTPUT_DIR):
        for filename in filenames:
            if filename.endswith(".mp3") :
                new_full_filepath = os.path.join(dirpath, filename[:-4] + "_.mp3")
                shutil.copyfile(mix_in_mp3s[mix_in_mp3s_index], new_full_filepath)
                mix_in_mp3s_index += 1
                if mix_in_mp3s_index >= mix_in_mp3s_size :
                    mix_in_mp3s_index = 0


if __name__ == '__main__':
    enumerateNewDownloads()
    cleanOldContent()
    extractNewDownloads()
    enumerateMixInLibrary()
    mixInMusic()
