import os
import re
import csv
import jwt
import json
import time
import random
import logging
import configs
import requests
from tqdm import tqdm
from dotenv import load_dotenv
from datetime import datetime, timezone

load_dotenv()

# --- CONSTANTS ---
EMAIL = os.getenv("EMAIL")
USERID = os.getenv("USERID")
TOKEN_CLIENT = os.getenv("TOKEN_CLIENT")

OUT_FOLDER = "out"
SKOOB_JSON_DATA_FILE = f"{OUT_FOLDER}/skoob-data-{USERID}.json"
GOODREADS_CSV_FILE = f"{OUT_FOLDER}/goodreads-library-{USERID}.csv"


# --- FUNCTIONS ---
# Initial checks
def check_config_status():
    logging.debug(f"Checking configs before start..")
    if not os.path.exists(OUT_FOLDER):
        logging.warning(f"Out folder {OUT_FOLDER}/ not found. Creating..")
        os.makedirs(OUT_FOLDER)
    # TODO Add JWT check to see if it's still valid
    if not TOKEN_CLIENT:
        logging.critical(f"TOKEN_CLIENT is not set in env file. Please, login using a browser and get the {configs.RED}JWT token{configs.RESET} from the headers.")
        exit(1)
    if not valid_token_client(TOKEN_CLIENT):
        logging.critical(f"TOKEN_CLIENT is expired or not valid. Please, login again using a browser and get the {configs.RED}new JWT token{configs.RESET} from the headers.")
        exit(1)
    if not USERID:
        logging.critical(f"USERID is not set in env file. Please, login using a browser and get the {configs.RED}USERID{configs.RESET} from your profile's URL.")
        exit(1)
    if not EMAIL:
        logging.critical(f"EMAIL is not set in env file. Please, add your {configs.RED}EMAIL{configs.RESET} to env file.")
        exit(1)
    logging.debug(f"Valid configs found. Proceeding..")


# Verifies if JWT token is expired before start
# WARNING: Just check its expiration, doesn't mean the token is valid for Skoob server
def valid_token_client(token) -> bool:
    try:
        payload = jwt.decode(token, options={"verify_signature": False})
        exp_timestamp = payload.get("exp")
        if exp_timestamp:
            current_timestamp = datetime.now(timezone.utc).timestamp()
            exp_date = datetime.fromtimestamp(exp_timestamp, timezone.utc)
            if current_timestamp > exp_timestamp:
                logging.error(f"Token expired! Expired at: {exp_date}")
                return False
            else:
                logging.debug(f"Token still active. Expires at: {exp_date}")
                return True
        else:
            logging.debug("No 'exp' claim found in this token")
            return False
    except jwt.InvalidTokenError:
        logging.debug(f"Token format is completely invalid")
        return False


def load_json_file(filename) -> json:
    if os.path.exists(filename):
        logging.info(f"Loading {configs.BLUE}{filename}{configs.RESET}..")
        with open(filename, "r", encoding="utf-8") as f:
            logging.info(f"File loaded successfully")
            return json.load(f)
    else:
        logging.warning(f"File {configs.BLUE}{filename}{configs.RESET} not found")
        return None


def save_json_file(filename, data):
    with open(filename, "w", encoding="utf-8") as f:
        logging.info(f"Saving {configs.GREEN}{filename}{configs.RESET}..")
        json.dump(data, f, indent=4, ensure_ascii=False)
        logging.info(f"File saved successfully")
    return


# Requests any data of any url from skoob website
def request_url(url, params={}) -> requests.Response:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Authorization": TOKEN_CLIENT,
        "Origin": "https://skoob.com.br",
        "Referer": "https://skoob.com.br/",
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.8"
    }
    try:
        response = requests.get(url=url, params=params, headers=headers, timeout=200)
        response.raise_for_status()
        return response
    except requests.exceptions.Timeout as err:
        logging.warning(f"Timeout reached: {err}")
    except requests.exceptions.HTTPError as err:
        logging.error(f"Error found: {err}")
        logging.error(f"Server response: {response.text}")
    except Exception as err:
        logging.error(f"Unexpected error occurred: {err}")


# Gets book ISBN from the html
def get_isbn(bookid) -> string:
    REGEX_ISBN = r"ISBN-\d+:\s*([\w]+)"
    logging.debug("Searching for ISBN number in html..")
    url = f"https://www.skoob.com.br/pt/book/{bookid}"
    html = request_url(url=url)
    if not hasattr(html, "text"):
        logging.warning(f"No response from server searching for {bookid}")
        return None
    search = re.search(REGEX_ISBN, html.text)
    if search:
        isbn = search.group(1)
        logging.debug(f"Found ISBN-{len(isbn)}: {isbn}")
        return isbn
    else:
        logging.warning(f"ISBN number not found for {bookid}")
        return None


# Gets individual book infos
def get_book_infos(bookid) -> json:
    logging.debug("Getting book info..")
    url = f"https://prd-api.skoob.com.br/api/v1/book/{bookid}/options"
    json = request_url(url=url).json()
    return json


# Gets full profile with complete book list
def get_profile() -> json:
    bookshelf_url = "https://prd-api.skoob.com.br/api/v1/bookshelf"
    params = {
        "page": 1,
        "limit": 15000, # Gets one page with all books
        "bookshelf_type": "book",
        "user_id": USERID,
        "filter": "all",
        "search_type": "title"
    }
    logging.info(f"Fetching profile and book list from Skoob..")
    json = request_url(url=bookshelf_url, params=params).json()
    return json


# Basically checks if all books have ISBN
# Otherwise, prints a list of missing ones to add manually later
def is_json_complete(json) -> bool:
    if not json:
        return None
    logging.info(f"Performing integrity check to existing database..")
    books_without_isbn = [
        (book["title"], book["edition_id"], book["ISBN"], book["ISBN13"])
        for book in json["books"] if book.get("ISBN") == "" and book.get("ISBN13") == ""
    ]
    if len(books_without_isbn) != 0:
        logging.warning(f"Found {len(books_without_isbn)} books without ISBN: ")
        for title, edition_id, isbn, isbn13 in books_without_isbn:
            print(f"- {title} (Skoob id: {edition_id})")
        return False
    else:
        logging.info(f"All books have all information needed")
        return True


# Gets all information and builds the database in JSON format
# If file exists, return it's data
def build_skoob_json() -> json:
    data = load_json_file(SKOOB_JSON_DATA_FILE)
    if data != None:
        return data
    # TODO Study the possibility to update json to synchronize with website if file exists
    else:
        logging.debug(f"Building {configs.GREEN}NEW{configs.RESET} json file")

        # Fetch user profile and book list
        profile = get_profile()
        book_list = profile['items']
        logging.info(f"Found {configs.BLUE}{profile["total_items"]} books{configs.RESET} in your account")

        # Remove some keys
        keys_to_remove = {"cover_filename", "slug", "book_id"}
        clean_books = [
            {key: value for key, value in book.items() if key not in keys_to_remove}
            for book in book_list
        ]

        logging.info(f"Getting book infos.. This process can take a while")
        # counter = 0
        complete_books = []
        for book in tqdm(clean_books, desc="Processing books", unit="book"):
            isbn_number = get_isbn(bookid=book['edition_id'])
            more_data = get_book_infos(bookid=book['edition_id'])
            isbn_type = "ISBN"
            if isbn_number:
                book['ISBN'] = isbn_number if len(isbn_number) == 10 else ''
                book['ISBN13'] = isbn_number if len(isbn_number) == 13 else ''
            else:
                book['ISBN'] = ""
                book['ISBN13'] = ""
            book['reading_goal_year'] = more_data['reading_goal_year']
            book['format'] = more_data['format']
            book['reading_dates'] = more_data['reading_dates']

            complete_books.append(book)
            # This is for avoid being caught by server while scraping data
            # Uncomment this part and the counter if needed
            # if counter % 3 == 0:
            #     time.sleep(random.randint(10,40))
            # counter+=1
            # if counter == 5: # Stop search in the first 25 books
            #     break         # Uncomment this for debug only

        data = {
            "total_items": profile["total_items"],
            "user": {
                "email": EMAIL,
                "id": profile['user']['id'],
                "name": profile['user']['name'],
                "pagemeter": profile['user']['pagemeter'],
            },
            "books": complete_books
        }

        logging.info(f"Data is ready")
        is_json_complete(data)
        save_json_file(SKOOB_JSON_DATA_FILE, data=data)
    return data


# Converts timestamp to a YYYY/MM/DD date format
def convert_date(timestamp) -> string:
    if timestamp:
        return timestamp[:10].replace("-", "/")


# Gets json data and generate a csv file for goodreads
# WARNING: If file exists, it's going to be overwriten!
def build_goodreads_csv():
    skoob_data = build_skoob_json()
    books = skoob_data['books']

    logging.info(f"Generating Goodreads csv file..")

    headers = [
        "Title", "Author", "Author l-f", "Additional Authors",
        "ISBN", "ISBN13", "My Rating", "Publisher", "Binding",
        "Number of Pages", "Year Published", "Original Publication Year",
        "Date Read", "Date Added", "Bookshelves", "Bookshelves with positions",
        "Exclusive Shelf", "My Review", "Spoiler", "Private Notes",
        "Read Count", "Owned Copies"
    ]

    status_map = {
        "want_to_read": "to-read",
        "reading": "currently-reading",
        "read": "read"
    }

    goodreads_data = []
    for book in books:
        book['status'] = status_map.get(book['status'], book['status'])
        # TODO debug why it's not adding started_at to csv
        goodreads_data.append(
            {
                'Title': book.get('title', ""),
                'ISBN': book.get('ISBN', ""),
                'ISBN13': book.get('ISBN13', ""),
                'My Rating': book.get('rating', "0"),
                'Bookshelves': book.get('status', ""),
                'Exclusive Shelf': book.get('status', ""),
                'Date Read': convert_date(book.get('finished_at', "")),
                'Date Added': convert_date(book.get('started_at', "")),
            }
        )

    logging.info(f"Saving {configs.GREEN}{GOODREADS_CSV_FILE}{configs.RESET}..")
    with open(GOODREADS_CSV_FILE, mode="w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        for book in goodreads_data:
            writer.writerow(book)
    logging.info(f"File saved successfully")
    return


# --- USER INTERFACE ---
def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def main_menu():
    while True:
        clear_screen()
        print("=" * 40)
        print("       SKOOB DATABASE EXPORTER     ")
        print("=" * 40)
        print()
        print(f" User: {configs.BLUE}{EMAIL}{configs.RESET}")
        print()
        print(" [1] Check existent Skoob database")
        print(" [2] Generate new Skoob local database")
        print(" [3] Generate new Goodreads CSV file")
        print(" [0] Exit")
        print("=" * 40)

        try:
            option = int(input("Choose an option: "))
            if option == 1:
                check_database()
            elif option == 2:
                generate_skoob_json()
            elif option == 3:
                generate_csv_goodreads()
            elif option == 0:
                print("\nExiting... See you!\n")
                break
            else:
                input("\n❌  Invalid option! Press Enter to try again...")
        except ValueError:
            input("\n⚠️   Please, enter just numbers! Press Enter...")

def check_database():
    clear_screen()
    print("--- CHECKING EXISTING DATABASE ---")
    print("")
    is_json_complete(load_json_file(filename=SKOOB_JSON_DATA_FILE))
    input("\nPress Enter to go to menu...")

def generate_skoob_json():
    clear_screen()
    print("--- GENERATING NEW DATABASE ---")
    print("")
    logging.info(f"Starting Skoob webscrap for user {configs.BLUE}{EMAIL}{configs.RESET}")
    build_skoob_json()
    input("\nPress Enter to go to menu...")

def generate_csv_goodreads():
    clear_screen()
    print("--- GENERATING CSV FILE FOR GOODREADS ---")
    print("")
    logging.info("Exporting struct data to Goodreads format...")
    build_goodreads_csv()
    input("\nPress Enter to go to menu...")

# --- MAIN FUNCTION ---
if __name__ == "__main__":
    check_config_status()
    main_menu()


# TODO
# Solve all TODOs
# Improvements
# Bugbounty and Bugfix
