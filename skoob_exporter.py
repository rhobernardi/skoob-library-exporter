import os
import re
import csv
import sys
import shutil
import jwt
import json
import time
import atexit
import random
import logging
import configs
import unicodedata
import requests
from tqdm import tqdm
from dotenv import load_dotenv
from datetime import datetime, timedelta, timezone

# Keeps the console window open when the packaged executable is started by a double click
def wait_before_closing():
    try:
        input("\n" + t("ui.press_enter_close"))
    except (EOFError, KeyboardInterrupt, ValueError):
        pass


# A packaged build changes to its own folder first, so .env and out/ sit next to skoob-library-exporter.exe
# The first run writes .env from the bundled env-template; the message is only
# printed later, after the language is chosen, so it is not a half translated screen
PACKAGED_FIRST_RUN = False
PACKAGED_ENV_ERROR = None
if getattr(sys, "frozen", False):
    os.chdir(os.path.dirname(os.path.abspath(sys.executable)))
    if not os.path.exists(".env"):
        template = os.path.join(getattr(sys, "_MEIPASS", os.getcwd()), "env-template")
        try:
            shutil.copyfile(template, ".env")
            PACKAGED_FIRST_RUN = True
        except OSError as err:
            PACKAGED_ENV_ERROR = err

load_dotenv()

# --- CONSTANTS ---
EMAIL = os.getenv("EMAIL")
USERID = os.getenv("USERID")
SKOOB_USERNAME = os.getenv("SKOOB_USERNAME")
TOKEN_CLIENT = os.getenv("TOKEN_CLIENT")
PASSWORD = os.getenv("PASSWORD")

OUT_FOLDER = "out"
SKOOB_JSON_DATA_FILE = f"{OUT_FOLDER}/skoob-data-{USERID}.json"
GOODREADS_CSV_FILE = f"{OUT_FOLDER}/goodreads-library-{USERID}.csv"

SKOOB_HOME_URL = "https://www.skoob.com.br/pt/"
SKOOB_BOOK_URL = "https://www.skoob.com.br/pt/book/{bookid}"
SKOOB_API_URL = "https://prd-api.skoob.com.br"
SKOOB_BROWSER_PROFILE = ".skoob-browser"
SKOOB_BROWSER_HEADLESS = os.getenv("SKOOB_HEADLESS", "true").lower() != "false"
SKOOB_BROWSER_FALLBACK = os.getenv("SKOOB_BROWSER_FALLBACK", "false").lower() == "true"
SKOOB_CHALLENGE_TIMEOUT = 300000
SKOOB_REQUEST_DELAY = float(os.getenv("SKOOB_REQUEST_DELAY", "2"))
SKOOB_RETRY_INCOMPLETE_DAYS = int(os.getenv("SKOOB_RETRY_INCOMPLETE_DAYS", "7"))
SKOOB_API_RETRIES = 2
SKOOB_RETRY_DELAYS = (15, 30, 60, 120, 300)
SKOOB_RETRY_STATUS = (403, 429, 500, 502, 503, 504)
AUTH_INPUT_ATTEMPTS = 3


# --- TEXTS ---
LANGUAGE_OPTIONS = (
    ("1", "English"),
    ("2", "Português (Brasil)"),
)
LANGUAGE_PROMPT = "  Language / Idioma [1]: "

LANG = "en"

TEXTS = {
    "en": {
        "ui.press_enter_close": "Press Enter to close...",
        "ui.press_enter_menu": "\nPress Enter to go to menu...",
        "ui.processing_books": "Processing books",
        "ui.unit_book": "book",
        "lang.invalid": "  Invalid option, try again.",
        "frozen.env_created": "\nA new .env was created next to the executable.",
        "frozen.env_fill": "Run it again: the credentials are asked in the terminal.",
        "frozen.env_error": "Could not create .env next to the executable: {err}",
        "auth.privacy_line_1": "The password typed here goes only to Skoob, over HTTPS, and is not written to this computer.",
        "auth.privacy_line_2": "Only the session token is saved, in the .env file. A password in .env is used only when you put it there yourself.",
        "auth.privacy_line_3": "This program has no server: the files it writes stay in out/, on this machine.",
        "auth.privacy_line_4": "Read the \"Authentication and privacy\" section in README.md.",
        "auth.email_prompt": "Skoob e-mail: ",
        "auth.email_prompt_default": "Skoob e-mail [{email}]: ",
        "auth.email_invalid": "That does not look like an e-mail address. Example: name@example.com",
        "auth.password_prompt": "Password (hidden): ",
        "auth.password_empty": "The password cannot be empty.",
        "auth.wrong_credentials": "The password login did not work ({attempt}/{total}).",
        "auth.too_many_attempts": "No valid login after {count} attempts.",
        "auth.login_cancelled": "Nothing was typed, so the login cannot continue.",
        "auth.login_failed_all": "There is no valid token in the env file and the terminal login did not return one.",
        "login.help_email": "Put EMAIL and PASSWORD in the env file to skip the questions, or paste the TOKEN_CLIENT JWT of a logged in browser session.",
        "login.no_browser": "The login is not done in a browser window.",
        "log.checking_configs": "Checking configs before start..",
        "log.creating_out_folder": "Out folder {folder}/ not found. Creating..",
        "log.token_expired": "TOKEN_CLIENT is expired or not valid. Logging in again..",
        "log.asking_credentials": "No usable token and no EMAIL + PASSWORD in the env file. Asking for the credentials here..",
        "log.trying_typed_password": "Logging in with the password typed in the terminal..",
        "log.userid_mismatch": "USERID in env file does not match the logged in account, using the API value",
        "log.username_mismatch": "SKOOB_USERNAME in env file does not match the logged in account, using the API value",
        "log.no_userid": "USERID is not set in env file and could not be read from the API. Please, login using a browser and get the {userid} from your profile's URL.",
        "log.no_email": "EMAIL is not set in env file and was not typed. Please, add your {email} to env file.",
        "log.valid_configs": "Valid configs found. Proceeding..",
        "log.token_expired_at": "Token expired! Expired at: {date}",
        "log.token_active_at": "Token still active. Expires at: {date}",
        "log.token_no_exp": "No 'exp' claim found in this token",
        "log.token_bad_format": "Token format is completely invalid",
        "log.loading_file": "Loading {file}..",
        "log.file_read_error": "Could not read {file}: {err}",
        "log.file_fix_or_delete": "Fix or delete the file and run again, nothing was changed",
        "log.file_loaded": "File loaded successfully",
        "log.file_not_found": "File {file} not found",
        "log.saving_file": "Saving {file}..",
        "log.file_saved": "File saved successfully",
        "log.playwright_missing": "Playwright is not installed. Run {pip} and {browser}.",
        "log.browser_starting": "Starting browser..",
        "log.browser_ready": "Browser is ready, reading the library..",
        "log.cloudflare_stuck": "Cloudflare is still asking for a human check. Run again with {headless} and solve it in the browser window.",
        "log.cloudflare_found": "Cloudflare challenge found, solve it in the browser window (waiting up to {timeout}s)..",
        "log.headless_warning": "The window is headless, so the challenge cannot be solved by hand. Run with {headless} to see it.",
        "log.page_not_loaded": "Skoob page not loaded after {timeout}s",
        "log.page_loaded": "Skoob page loaded after {timeout}s",
        "log.rsc_error": "Could not read the RSC payload: {err}",
        "log.rsc_fallback": "RSC payload unavailable, loading the book page of {book} in the browser..",
        "log.browser_closing": "Closing browser..",
        "log.env_save_error": "Could not save {name} to {path}: {err}",
        "log.env_saved": "{name} saved to {path}",
        "log.reading_profile": "Reading the user profile from the API..",
        "log.profile_unreachable": "Could not reach the user API: {err}",
        "log.profile_status": "The user API answered {status}",
        "log.profile_no_json": "The user API did not return JSON",
        "log.userid_found": "User code found in the API ({key})",
        "log.username_found": "User name found in the API ({key})",
        "log.profile_nothing": "Nothing useful in the user API, keys returned: {keys}",
        "log.password_skipped": "EMAIL or PASSWORD not set, skipping the password login",
        "log.password_login": "Logging in with the account password..",
        "log.login_unreachable": "Could not reach the login API: {err}",
        "log.login_email_unknown": "The login API did not find this e-mail.",
        "log.login_failed": "The login was refused (API answered {status}). Check the e-mail and the password.",
        "log.login_no_json": "The login API did not return JSON",
        "log.login_invalid_token": "The login API did not return a valid token",
        "log.login_ok_password": "Logged in with the password, the token expires at {expiration}",
        "log.timeout": "Timeout reached: {err}",
        "log.request_error": "Error found: {err}",
        "log.server_response": "Server response: {text}",
        "log.unexpected_error": "Unexpected error occurred: {err}",
        "log.retry_wait": "Skoob did not answer as expected, waiting {seconds}s before retrying ({attempt}/{total})..",
        "log.giving_up": "Giving up on {url} after {attempts} attempts",
        "log.book_api_no_json": "Book API did not return JSON for {book}",
        "log.searching_isbn": "Searching for ISBN numbers..",
        "log.isbn_api_failed": "The book API could not be read for {book}, keeping the ISBN as it is",
        "log.no_isbn": "No ISBN registered for {title} ({book}), leaving it empty. Run with {fallback} to read the book page in a browser.",
        "log.isbn_from_page": "ISBN not returned by the API, reading the book page of {book} in the browser..",
        "log.isbn_found": "Found ISBN-10: {isbn10} / ISBN-13: {isbn13}",
        "log.isbn_found_single": "Found ISBN-{digits}: {isbn}",
        "log.isbn_not_found": "ISBN number not found for {book}",
        "log.getting_book_info": "Getting book info..",
        "log.options_failed": "The book options could not be read for {book}, leaving them empty",
        "log.options_no_json": "The book options did not return JSON for {book}, leaving them empty",
        "log.fetching_profile": "Fetching profile and book list from Skoob..",
        "log.integrity_check": "Performing integrity check to existing database..",
        "log.books_without_isbn": "Found {count} books without ISBN: ",
        "log.all_complete": "All books have all information needed",
        "log.no_changes": "No changes in the database",
        "log.changes_count": "Database changes: {added} added, {updated} updated, {removed} removed",
        "log.books_found": "Found {count} books in your account",
        "log.skip_no_edition": "Skipping {title} because the bookshelf item has no edition id",
        "log.database_state": "Existing database: {kept} books up to date, {to_fetch} to fetch or update",
        "log.getting_infos": "Getting book infos.. This process can take a while",
        "log.duplicate_edition": "Skipping a duplicated edition {edition} of {title}",
        "log.duplicate_isbn": "Book {title} is already in the database with the ISBN {isbn}, keeping one record",
        "log.count_mismatch": "The account has {shelf} books, the database has {database}",
        "log.data_ready": "Data is ready",
        "log.generating_csv": "Generating Goodreads csv file..",
        "log.starting_export": "Starting Skoob library export for user {email}",
        "log.exporting_goodreads": "Exporting struct data to Goodreads format...",
        "report.empty": "(empty)",
        "report.no_changes": "No changes: the database already matches the shelf.",
        "report.changes_title": "Database changes ({count}):",
        "report.added": " - {title} (Skoob id: {edition}) added",
        "report.updated": " - {title} (Skoob id: {edition}) updated: {changes}",
        "report.removed": " - {title} (Skoob id: {edition}) removed",
        "report.book_line": "- {title} (Skoob id: {edition})",
        "menu.title": "SKOOB LIBRARY EXPORTER",
        "menu.user": " User: {email}",
        "menu.check_db": " [1] Check local Skoob database",
        "menu.export": " [2] Export Skoob library",
        "menu.csv": " [3] Generate Goodreads CSV file to import",
        "menu.both": " [4] Export Skoob library and generate Goodreads CSV",
        "menu.exit": " [0] Exit",
        "menu.prompt": "Choose an option: ",
        "menu.invalid": "❌  Invalid option! Press Enter to try again...",
        "menu.not_number": "⚠️   Please, enter just numbers! Press Enter...",
        "menu.exiting": "\nExiting... See you!\n",
        "ui.check_title": "--- CHECKING EXISTING DATABASE ---",
        "ui.export_title": "--- EXPORTING SKOOB LIBRARY ---",
        "ui.csv_title": "--- GENERATING CSV FILE TO IMPORT ---",
        "ui.both_title": "--- EXPORTING SKOOB LIBRARY AND GENERATING CSV FILE ---",
    },
    "pt": {
        "ui.press_enter_close": "Pressione Enter para fechar...",
        "ui.press_enter_menu": "\nPressione Enter para voltar ao menu...",
        "ui.processing_books": "Processando livros",
        "ui.unit_book": "livro",
        "lang.invalid": "  Opção inválida, tente de novo.",
        "frozen.env_created": "\nUm novo .env foi criado ao lado do executável.",
        "frozen.env_fill": "Execute de novo: as credenciais são pedidas no terminal.",
        "frozen.env_error": "Não foi possível criar o .env ao lado do executável: {err}",
        "auth.privacy_line_1": "A senha digitada aqui vai apenas para o Skoob, por HTTPS, e não é escrita neste computador.",
        "auth.privacy_line_2": "Só o token de sessão é salvo, no arquivo .env. Uma senha no .env só é usada se você mesmo a colocar lá.",
        "auth.privacy_line_3": "Este programa não tem servidor: os arquivos que ele gera ficam em out/, nesta máquina.",
        "auth.privacy_line_4": "Leia a seção \"Authentication and privacy\" do README.md.",
        "auth.email_prompt": "E-mail do Skoob: ",
        "auth.email_prompt_default": "E-mail do Skoob [{email}]: ",
        "auth.email_invalid": "Isso não parece um e-mail. Exemplo: nome@exemplo.com",
        "auth.password_prompt": "Senha (oculta): ",
        "auth.password_empty": "A senha não pode ficar vazia.",
        "auth.wrong_credentials": "O login por senha não funcionou ({attempt}/{total}).",
        "auth.too_many_attempts": "Nenhum login válido depois de {count} tentativas.",
        "auth.login_cancelled": "Nada foi digitado, então o login não pode continuar.",
        "auth.login_failed_all": "Não há token válido no arquivo env e o login pelo terminal não devolveu nenhum.",
        "login.help_email": "Preencha EMAIL e PASSWORD no arquivo env para pular as perguntas, ou cole o JWT do TOKEN_CLIENT de uma sessão já logada no navegador.",
        "login.no_browser": "O login não é feito em uma janela de navegador.",
        "log.checking_configs": "Conferindo as configurações antes de começar..",
        "log.creating_out_folder": "Pasta {folder}/ não encontrada. Criando..",
        "log.token_expired": "TOKEN_CLIENT expirado ou inválido. Fazendo login de novo..",
        "log.asking_credentials": "Sem token utilizável e sem EMAIL + PASSWORD no arquivo env. Pedindo as credenciais aqui..",
        "log.trying_typed_password": "Fazendo login com a senha digitada no terminal..",
        "log.userid_mismatch": "O USERID do arquivo env não é o da conta logada, usando o valor da API",
        "log.username_mismatch": "O SKOOB_USERNAME do arquivo env não é o da conta logada, usando o valor da API",
        "log.no_userid": "USERID não está no arquivo env e não pôde ser lido da API. Faça login no navegador e pegue o {userid} na URL do seu perfil.",
        "log.no_email": "EMAIL não está no arquivo env e não foi digitado. Adicione seu {email} ao arquivo env.",
        "log.valid_configs": "Configurações válidas encontradas. Prosseguindo..",
        "log.token_expired_at": "Token expirado! Expirou em: {date}",
        "log.token_active_at": "Token ainda ativo. Expira em: {date}",
        "log.token_no_exp": "Este token não tem a claim 'exp'",
        "log.token_bad_format": "O formato do token é completamente inválido",
        "log.loading_file": "Carregando {file}..",
        "log.file_read_error": "Não foi possível ler {file}: {err}",
        "log.file_fix_or_delete": "Corrija ou apague o arquivo e execute de novo, nada foi alterado",
        "log.file_loaded": "Arquivo carregado com sucesso",
        "log.file_not_found": "Arquivo {file} não encontrado",
        "log.saving_file": "Salvando {file}..",
        "log.file_saved": "Arquivo salvo com sucesso",
        "log.playwright_missing": "Playwright não está instalado. Rode {pip} e {browser}.",
        "log.browser_starting": "Iniciando o navegador..",
        "log.browser_ready": "Navegador pronto, lendo a estante..",
        "log.cloudflare_stuck": "O Cloudflare ainda pede verificação humana. Rode de novo com {headless} e resolva na janela do navegador.",
        "log.cloudflare_found": "Desafio do Cloudflare encontrado, resolva na janela do navegador (aguardando até {timeout}s)..",
        "log.headless_warning": "A janela está em headless, então o desafio não pode ser resolvido à mão. Rode com {headless} para vê-la.",
        "log.page_not_loaded": "Página do Skoob não carregou depois de {timeout}s",
        "log.page_loaded": "Página do Skoob carregada depois de {timeout}s",
        "log.rsc_error": "Não foi possível ler o payload RSC: {err}",
        "log.rsc_fallback": "Payload RSC indisponível, carregando a página do livro {book} no navegador..",
        "log.browser_closing": "Fechando o navegador..",
        "log.env_save_error": "Não foi possível salvar {name} em {path}: {err}",
        "log.env_saved": "{name} salvo em {path}",
        "log.reading_profile": "Lendo o perfil do usuário na API..",
        "log.profile_unreachable": "Não foi possível alcançar a API do usuário: {err}",
        "log.profile_status": "A API do usuário respondeu {status}",
        "log.profile_no_json": "A API do usuário não devolveu JSON",
        "log.userid_found": "Código do usuário encontrado na API ({key})",
        "log.username_found": "Nome do usuário encontrado na API ({key})",
        "log.profile_nothing": "Nada útil na API do usuário, chaves devolvidas: {keys}",
        "log.password_skipped": "EMAIL ou PASSWORD não definidos, pulando o login por senha",
        "log.password_login": "Fazendo login com a senha da conta..",
        "log.login_unreachable": "Não foi possível alcançar a API de login: {err}",
        "log.login_email_unknown": "A API de login não encontrou este e-mail.",
        "log.login_failed": "O login foi recusado (a API respondeu {status}). Confira o e-mail e a senha.",
        "log.login_no_json": "A API de login não devolveu JSON",
        "log.login_invalid_token": "A API de login não devolveu um token válido",
        "log.login_ok_password": "Login feito com a senha, o token expira em {expiration}",
        "log.timeout": "Tempo esgotado: {err}",
        "log.request_error": "Erro encontrado: {err}",
        "log.server_response": "Resposta do servidor: {text}",
        "log.unexpected_error": "Erro inesperado: {err}",
        "log.retry_wait": "O Skoob não respondeu como esperado, aguardando {seconds}s antes de tentar de novo ({attempt}/{total})..",
        "log.giving_up": "Desistindo de {url} depois de {attempts} tentativas",
        "log.book_api_no_json": "A API do livro não devolveu JSON para {book}",
        "log.searching_isbn": "Procurando números de ISBN..",
        "log.isbn_api_failed": "Não foi possível ler a API do livro {book}, mantendo o ISBN como está",
        "log.no_isbn": "Nenhum ISBN registrado para {title} ({book}), ficando vazio. Rode com {fallback} para ler a página do livro no navegador.",
        "log.isbn_from_page": "A API não devolveu o ISBN, lendo a página do livro {book} no navegador..",
        "log.isbn_found": "Encontrado ISBN-10: {isbn10} / ISBN-13: {isbn13}",
        "log.isbn_found_single": "Encontrado ISBN-{digits}: {isbn}",
        "log.isbn_not_found": "Número de ISBN não encontrado para {book}",
        "log.getting_book_info": "Obtendo informações do livro..",
        "log.options_failed": "Não foi possível ler as opções do livro {book}, ficando vazias",
        "log.options_no_json": "As opções do livro não devolveram JSON para {book}, ficando vazias",
        "log.fetching_profile": "Buscando perfil e lista de livros no Skoob..",
        "log.integrity_check": "Fazendo checagem de integridade do banco existente..",
        "log.books_without_isbn": "Encontrados {count} livros sem ISBN: ",
        "log.all_complete": "Todos os livros têm as informações necessárias",
        "log.no_changes": "Nenhuma mudança no banco de dados",
        "log.changes_count": "Mudanças no banco: {added} adicionados, {updated} atualizados, {removed} removidos",
        "log.books_found": "Encontrados {count} livros na sua conta",
        "log.skip_no_edition": "Pulando {title} porque o item da estante não tem id de edição",
        "log.database_state": "Banco existente: {kept} livros em dia, {to_fetch} a buscar ou atualizar",
        "log.getting_infos": "Obtendo informações dos livros.. Isso pode demorar",
        "log.duplicate_edition": "Pulando a edição {edition} duplicada de {title}",
        "log.duplicate_isbn": "O livro {title} já está no banco com o ISBN {isbn}, mantendo um registro",
        "log.count_mismatch": "A conta tem {shelf} livros, o banco tem {database}",
        "log.data_ready": "Os dados estão prontos",
        "log.generating_csv": "Gerando o arquivo csv do Goodreads..",
        "log.starting_export": "Iniciando a exportação da estante de {email}",
        "log.exporting_goodreads": "Exportando os dados para o formato Goodreads...",
        "report.empty": "(vazio)",
        "report.no_changes": "Nenhuma mudança: o banco já corresponde à estante.",
        "report.changes_title": "Mudanças no banco ({count}):",
        "report.added": " - {title} (id Skoob: {edition}) adicionado",
        "report.updated": " - {title} (id Skoob: {edition}) atualizado: {changes}",
        "report.removed": " - {title} (id Skoob: {edition}) removido",
        "report.book_line": "- {title} (id Skoob: {edition})",
        "menu.title": "SKOOB LIBRARY EXPORTER",
        "menu.user": " Usuário: {email}",
        "menu.check_db": " [1] Conferir o banco local do Skoob",
        "menu.export": " [2] Exportar a estante do Skoob",
        "menu.csv": " [3] Gerar o CSV do Goodreads para importar",
        "menu.both": " [4] Exportar a estante e gerar o CSV do Goodreads",
        "menu.exit": " [0] Sair",
        "menu.prompt": "Escolha uma opção: ",
        "menu.invalid": "❌  Opção inválida! Pressione Enter para tentar de novo...",
        "menu.not_number": "⚠️   Digite apenas números! Pressione Enter...",
        "menu.exiting": "\nSaindo... Até logo!\n",
        "ui.check_title": "--- CONFERINDO O BANCO EXISTENTE ---",
        "ui.export_title": "--- EXPORTANDO A ESTANTE DO SKOOB ---",
        "ui.csv_title": "--- GERANDO O CSV PARA IMPORTAR ---",
        "ui.both_title": "--- EXPORTANDO A ESTANTE E GERANDO O CSV ---",
    },
}


# Returns the text of one key in the chosen language, falling back to English
def t(key, **kwargs) -> str:
    text = TEXTS.get(LANG, TEXTS["en"]).get(key)
    if text is None:
        text = TEXTS["en"].get(key, key)
    return text.format(**kwargs) if kwargs else text


# Sets the language of every text and log line
def set_language(code):
    global LANG
    LANG = code if code in TEXTS else "en"


# --- FUNCTIONS ---
# Explains how the credentials have to be provided, then stops the run
# The login is not done in a browser window because Cloudflare blocks it
def login_required(reason):
    logging.critical(reason)
    logging.critical(t("login.help_email"))
    logging.critical(t("login.no_browser"))
    exit(1)


# Initial checks
def check_config_status():
    global TOKEN_CLIENT, USERID, SKOOB_USERNAME, EMAIL
    logging.debug(t("log.checking_configs"))
    if not os.path.exists(OUT_FOLDER):
        logging.warning(t("log.creating_out_folder", folder=OUT_FOLDER))
        os.makedirs(OUT_FOLDER)
    if not (TOKEN_CLIENT and valid_token_client(TOKEN_CLIENT)):
        if TOKEN_CLIENT:
            logging.warning(t("log.token_expired"))
        # An expired value must not survive, or the login below is skipped
        TOKEN_CLIENT = None
        # A password left in the env file is tried once only, so a stale value
        # does not risk locking the account
        if EMAIL and PASSWORD:
            TOKEN_CLIENT = login_with_password()
        # Nothing in the env file worked: the credentials are asked in the
        # terminal, and a password typed there is never written to disk
        if not TOKEN_CLIENT:
            logging.warning(t("log.asking_credentials"))
            TOKEN_CLIENT = login_from_prompt()
        if not TOKEN_CLIENT:
            login_required(t("auth.login_failed_all"))
        save_token_client(TOKEN_CLIENT)
    profile = get_profile_from_api(TOKEN_CLIENT)
    if profile.get("userid") and profile["userid"] != USERID:
        if USERID:
            logging.warning(t("log.userid_mismatch"))
        USERID = profile["userid"]
        save_env_value("USERID", USERID)
    if profile.get("username") and profile["username"] != SKOOB_USERNAME:
        if SKOOB_USERNAME:
            logging.warning(t("log.username_mismatch"))
        SKOOB_USERNAME = profile["username"]
        save_env_value("SKOOB_USERNAME", SKOOB_USERNAME)
    if not USERID:
        logging.critical(t("log.no_userid", userid=f"{configs.RED}USERID{configs.RESET}"))
        exit(1)
    refresh_output_files()
    if not EMAIL:
        logging.critical(t("log.no_email", email=f"{configs.RED}EMAIL{configs.RESET}"))
        exit(1)
    logging.debug(t("log.valid_configs"))


# Reads the expiration date of a JWT without checking its signature
# Returns None when the value is not a JWT or has no expiration date
def token_expiration(token):
    try:
        payload = jwt.decode(token, options={"verify_signature": False})
        exp_timestamp = payload.get("exp")
        if not exp_timestamp:
            return None
        return datetime.fromtimestamp(exp_timestamp, timezone.utc)
    except (jwt.InvalidTokenError, TypeError, ValueError):
        return None


# Tells if the token is a JWT whose expiration date is in the future
def is_token_active(token) -> bool:
    expiration = token_expiration(token)
    return expiration is not None and expiration > datetime.now(timezone.utc)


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
                logging.error(t("log.token_expired_at", date=exp_date))
                return False
            else:
                logging.debug(t("log.token_active_at", date=exp_date))
                return True
        else:
            logging.debug(t("log.token_no_exp"))
            return False
    except jwt.InvalidTokenError:
        logging.debug(t("log.token_bad_format"))
        return False


def load_json_file(filename) -> json:
    if os.path.exists(filename):
        logging.info(t("log.loading_file", file=f"{configs.BLUE}{filename}{configs.RESET}"))
        try:
            with open(filename, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (json.JSONDecodeError, OSError) as err:
            logging.critical(t("log.file_read_error", file=f"{configs.BLUE}{filename}{configs.RESET}", err=err))
            logging.critical(t("log.file_fix_or_delete"))
            exit(1)
        logging.info(t("log.file_loaded"))
        return data
    else:
        logging.warning(t("log.file_not_found", file=f"{configs.BLUE}{filename}{configs.RESET}"))
        return None


def save_json_file(filename, data):
    with open(filename, "w", encoding="utf-8") as f:
        logging.info(t("log.saving_file", file=f"{configs.GREEN}{filename}{configs.RESET}"))
        json.dump(data, f, indent=4, ensure_ascii=False)
        logging.info(t("log.file_saved"))
    return


# --- BROWSER ---
# Cloudflare blocks plain requests on the book pages, so one Chromium instance is kept alive
# to solve the challenge once and then read the pages through its cookies
class SkoobBrowser:
    def __init__(self):
        self._playwright = None
        self._context = None
        self._page = None

    # Starts Chromium and solves the Cloudflare challenge on the home page
    def start(self, headless=None):
        if self._page is not None:
            return self
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            logging.critical(t(
                "log.playwright_missing",
                pip=f"{configs.RED}pip install -r requirements.txt{configs.RESET}",
                browser=f"{configs.RED}python -m playwright install chromium{configs.RESET}"
            ))
            exit(1)
        logging.info(t("log.browser_starting"))
        self._playwright = sync_playwright().start()
        self._context = self._playwright.chromium.launch_persistent_context(
            user_data_dir=SKOOB_BROWSER_PROFILE,
            headless=SKOOB_BROWSER_HEADLESS if headless is None else headless,
            locale="pt-BR",
            timezone_id="America/Sao_Paulo",
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            args=["--disable-blink-features=AutomationControlled"]
        )
        self._page = self._context.pages[0] if self._context.pages else self._context.new_page()
        self._page.goto(SKOOB_HOME_URL, wait_until="domcontentloaded", timeout=60000)
        if not self._wait_cloudflare():
            logging.critical(t("log.cloudflare_stuck", headless=f"{configs.RED}SKOOB_HEADLESS=false{configs.RESET}"))
            exit(1)
        logging.info(t("log.browser_ready"))
        return self

    # Tells if the loaded page is the real Skoob app, not a Cloudflare challenge
    def _is_skoob_page(self):
        try:
            return self._page.evaluate(
                """() => {
                    const onSkoob = location.hostname.endsWith("skoob.com.br");
                    const notChallenge = !/just a moment|um momento|attention required|verificando/i.test(document.title);
                    const hasApp = document.querySelectorAll('script[src*="_next/"]').length > 0;
                    return onSkoob && notChallenge && hasApp;
                }"""
            )
        except Exception:
            return False

    # Waits until the human solves the Cloudflare challenge in the visible window
    def _wait_cloudflare(self, timeout=SKOOB_CHALLENGE_TIMEOUT):
        waited = 0
        if not self._is_skoob_page():
            logging.info(t("log.cloudflare_found", timeout=timeout // 1000))
            if SKOOB_BROWSER_HEADLESS:
                logging.warning(t("log.headless_warning", headless=f"{configs.RED}SKOOB_HEADLESS=false{configs.RESET}"))
        while not self._is_skoob_page() and waited < timeout:
            self._page.wait_for_timeout(1000)
            waited += 1000
        if not self._is_skoob_page():
            logging.warning(t("log.page_not_loaded", timeout=timeout // 1000))
            return False
        if waited:
            logging.info(t("log.page_loaded", timeout=waited / 1000))
        return True

    # Reads the Next.js RSC payload from inside the page: the same request made
    # outside the browser is blocked by Cloudflare, even with a cleared session
    def _get_rsc_payload(self, url) -> str:
        try:
            payload = self._page.evaluate(
                """async (url) => {
                    const response = await fetch(url, { headers: { RSC: "1" } });
                    const contentType = response.headers.get("content-type") || "";
                    if (!response.ok || !contentType.includes("text/x-component")) return "";
                    return await response.text();
                }""",
                f"{url}?_rsc=1"
            )
        except Exception as err:
            logging.debug(t("log.rsc_error", err=err))
            return ""
        return payload or ""

    # Returns the book page, preferring the smaller Next.js RSC payload
    def get_book_page(self, bookid) -> str:
        if self._page is None:
            self.start()
        url = SKOOB_BOOK_URL.format(bookid=bookid)
        payload = self._get_rsc_payload(url)
        if payload:
            return payload
        logging.debug(t("log.rsc_fallback", book=bookid))
        self._page.goto(url, wait_until="domcontentloaded", timeout=60000)
        self._wait_cloudflare()
        return self._page.content()

    # Closes the browser if it was started
    def close(self):
        if self._context is not None:
            logging.debug(t("log.browser_closing"))
            self._context.close()
            self._context = None
            self._page = None
        if self._playwright is not None:
            self._playwright.stop()
            self._playwright = None


BROWSER = SkoobBrowser()
atexit.register(BROWSER.close)


# Rewrites one variable in the .env file, keeping every other line untouched
def save_env_value(name, value) -> bool:
    path = ".env"
    line = f"{name}={value}"
    try:
        lines = []
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                lines = f.read().splitlines()
        for index, current in enumerate(lines):
            if current.strip().startswith(f"{name}="):
                lines[index] = line
                break
        else:
            lines.append(line)
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
    except OSError as err:
        logging.warning(t("log.env_save_error", name=name, path=path, err=err))
        return False
    logging.info(t("log.env_saved", name=name, path=f"{configs.BLUE}{path}{configs.RESET}"))
    return True


# Saves the token with the name the program reads it from
def save_token_client(token) -> bool:
    return save_env_value("TOKEN_CLIENT", token)


# Turns any text into a lowercase piece that is safe for a file name
def safe_filename_part(value) -> str:
    text = unicodedata.normalize("NFKD", str(value or "")).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^A-Za-z0-9._-]+", "-", text).strip("-._").lower()


# Rebuilds the output file names, which are built at import time with USERID
def refresh_output_files():
    global SKOOB_JSON_DATA_FILE, GOODREADS_CSV_FILE
    name = safe_filename_part(SKOOB_USERNAME)
    suffix = f"{USERID}-{name}" if name else str(USERID)
    SKOOB_JSON_DATA_FILE = f"{OUT_FOLDER}/skoob-data-{suffix}.json"
    GOODREADS_CSV_FILE = f"{OUT_FOLDER}/goodreads-library-{suffix}.csv"


# Reads the code and the name of the logged in user from the API, so the values
# in the env file are only used when the API cannot be read
# Never logs the response values, only its keys when nothing is found
def get_profile_from_api(token) -> dict:
    if not token:
        return {}
    logging.info(t("log.reading_profile"))
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Authorization": token,
        "Origin": "https://skoob.com.br",
        "Referer": "https://skoob.com.br/",
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.8"
    }
    try:
        response = requests.get(url=f"{SKOOB_API_URL}/api/v1/user/me", headers=headers, timeout=60)
    except requests.exceptions.RequestException as err:
        logging.warning(t("log.profile_unreachable", err=err))
        return {}
    if response.status_code != 200:
        logging.warning(t("log.profile_status", status=response.status_code))
        return {}
    try:
        data = response.json() or {}
    except ValueError:
        logging.error(t("log.profile_no_json"))
        return {}
    sources = [data]
    for key in ("user", "data"):
        if isinstance(data.get(key), dict):
            sources.append(data[key])
    profile = {}
    for source in sources:
        for key in ("id", "user_id", "userId", "_id"):
            if "userid" not in profile and source.get(key):
                profile["userid"] = str(source[key])
                logging.info(t("log.userid_found", key=key))
        for key in ("username", "nickname", "user_name", "slug"):
            if "username" not in profile and source.get(key):
                profile["username"] = str(source[key])
                logging.info(t("log.username_found", key=key))
    if not profile:
        logging.warning(t("log.profile_nothing", keys=sorted(data.keys())))
    return profile


# Headers of the login request, which the API accepts without Cloudflare
def login_headers() -> dict:
    return {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Origin": "https://skoob.com.br",
        "Referer": "https://skoob.com.br/",
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.8",
        "Content-Type": "application/json",
        "platform-origin-login": "web"
    }


# Logs in with the account password, which the API accepts without Cloudflare
# The credentials come from the env file or from the terminal prompt, and are
# never written back: only the returned token is
# Never logs the password or the token, only the expiration date
def login_with_password(email=None, password=None) -> str:
    email = email or EMAIL
    password = password if password is not None else PASSWORD
    if not email or not password:
        logging.debug(t("log.password_skipped"))
        return None
    logging.info(t("log.password_login"))
    try:
        response = requests.post(
            url=f"{SKOOB_API_URL}/api/v1/user/signin-by-password",
            json={"email": email, "password": password},
            headers=login_headers(),
            timeout=60
        )
    except requests.exceptions.RequestException as err:
        logging.warning(t("log.login_unreachable", err=err))
        return None
    if response.status_code == 404:
        logging.warning(t("log.login_email_unknown"))
        return None
    if response.status_code != 200:
        logging.warning(t("log.login_failed", status=response.status_code))
        return None
    try:
        token = (response.json() or {}).get("token")
    except ValueError:
        logging.error(t("log.login_no_json"))
        return None
    if not is_token_active(token):
        logging.warning(t("log.login_invalid_token"))
        return None
    logging.info(t("log.login_ok_password", expiration=token_expiration(token)))
    return token


# Tells if the text looks like an e-mail address
def looks_like_email(text) -> bool:
    return bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", (text or "").strip()))


# Asks for the Skoob e-mail, keeping the one from the env file as the default
def ask_email(default="") -> str:
    prompt = t("auth.email_prompt_default", email=default) if default else t("auth.email_prompt")
    answer = input(prompt).strip()
    if not answer and default:
        return default
    if looks_like_email(answer):
        return answer
    print(t("auth.email_invalid"))
    return None


# Reads a password from the keyboard, printing one '*' per character
# Falls back to getpass when stdin is not a terminal (piped input)
def ask_password(prompt) -> str:
    sys.stdout.write(prompt)
    sys.stdout.flush()
    if not sys.stdin.isatty():
        import getpass
        password = getpass.getpass("")
        sys.stdout.write("\n")
        sys.stdout.flush()
        return password
    characters = []
    try:
        if os.name == "nt":
            import msvcrt
            while True:
                key = msvcrt.getwch()
                if key in ("\r", "\n"):
                    break
                if key == "\x03":
                    raise KeyboardInterrupt
                if key in ("\x08", "\x7f"):
                    if characters:
                        characters.pop()
                        sys.stdout.write("\b \b")
                        sys.stdout.flush()
                elif key in ("\x00", "\xe0"):
                    # Arrow and function keys send two codes, the second one is dropped
                    msvcrt.getwch()
                else:
                    characters.append(key)
                    sys.stdout.write("*")
                    sys.stdout.flush()
        else:
            import termios
            import tty
            handle = sys.stdin.fileno()
            previous = termios.tcgetattr(handle)
            try:
                tty.setraw(handle)
                while True:
                    key = sys.stdin.read(1)
                    if key in ("\r", "\n"):
                        break
                    if key == "\x03":
                        raise KeyboardInterrupt
                    if key in ("\x08", "\x7f"):
                        if characters:
                            characters.pop()
                            sys.stdout.write("\b \b")
                            sys.stdout.flush()
                    else:
                        characters.append(key)
                        sys.stdout.write("*")
                        sys.stdout.flush()
            finally:
                termios.tcsetattr(handle, termios.TCSADRAIN, previous)
    finally:
        sys.stdout.write("\n")
        sys.stdout.flush()
    return "".join(characters)


# Says where the credentials go, then asks them: the password typed here only
# exists in memory for the one request that uses it
def print_credentials_notice():
    print()
    print(f"  {configs.GREEN}{t('auth.privacy_line_1')}{configs.RESET}")
    print(f"  {t('auth.privacy_line_2')}")
    print(f"  {t('auth.privacy_line_3')}")
    print(f"  {t('auth.privacy_line_4')}")
    print()


# Asks the credentials in the terminal until the login returns a token
# The e-mail is saved to the env file, the password never is
def login_from_prompt() -> str:
    global EMAIL
    print_credentials_notice()
    for attempt in range(1, AUTH_INPUT_ATTEMPTS + 1):
        email = ask_email(EMAIL)
        if not email:
            print(t("auth.login_cancelled"))
            return None
        password = ask_password(t("auth.password_prompt"))
        if not password:
            print(t("auth.password_empty"))
            continue
        logging.info(t("log.trying_typed_password"))
        token = login_with_password(email=email, password=password)
        if token:
            if email != EMAIL:
                EMAIL = email
                save_env_value("EMAIL", email)
            return token
        print(t("auth.wrong_credentials", attempt=attempt, total=AUTH_INPUT_ATTEMPTS))
    print(t("auth.too_many_attempts", count=AUTH_INPUT_ATTEMPTS))
    return None


# Requests any data of any url from skoob website
# Cloudflare answers 403/429 when it thinks the requests are too fast, so those
# answers are retried after a backoff instead of failing the whole book
def request_url(url, params={}, retries=0) -> requests.Response:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Authorization": TOKEN_CLIENT,
        "Origin": "https://skoob.com.br",
        "Referer": "https://skoob.com.br/",
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.8"
    }
    response = None
    for attempt in range(retries + 1):
        try:
            response = requests.get(url=url, params=params, headers=headers, timeout=200)
            response.raise_for_status()
            return response
        except requests.exceptions.Timeout as err:
            logging.warning(t("log.timeout", err=err))
        except requests.exceptions.HTTPError as err:
            logging.error(t("log.request_error", err=err))
            logging.error(t("log.server_response", text=response.text))
            if response.status_code not in SKOOB_RETRY_STATUS:
                return None
        except Exception as err:
            logging.error(t("log.unexpected_error", err=err))
            return None
        if attempt < retries:
            wait = SKOOB_RETRY_DELAYS[min(attempt, len(SKOOB_RETRY_DELAYS) - 1)] + random.uniform(0, 5)
            logging.warning(t("log.retry_wait", seconds=f"{wait:.0f}", attempt=attempt + 1, total=retries))
            time.sleep(wait)
    logging.error(t("log.giving_up", url=url, attempts=retries + 1))
    return None


# Reads the ISBN numbers from the book API, which is not behind Cloudflare
# Returns None when the API could not be read, so a blocked request is not
# mistaken for a book that has no ISBN
def get_isbn_from_api(bookid) -> dict:
    response = request_url(url=f"{SKOOB_API_URL}/api/v1/book/{bookid}", retries=SKOOB_API_RETRIES)
    if response is None:
        return None
    try:
        book = response.json()
    except ValueError:
        logging.error(t("log.book_api_no_json", book=bookid))
        return None
    isbn10 = book.get("isbn10") or ""
    isbn13 = book.get("isbn13") or ""
    if not isbn10 and not isbn13:
        return {}
    logging.debug(t("log.isbn_found", isbn10=isbn10, isbn13=isbn13))
    return {"isbn10": isbn10, "isbn13": isbn13}


# Gets the book ISBN-10 and ISBN-13, from the API or from the book page
# Returns None when the source could not be read, so the caller does not erase
# an ISBN it already has with the empty strings of a failed request
def get_isbn(bookid, title="") -> dict:
    REGEX_ISBN10 = r'"isbn10":"([\dXx]+)"'
    REGEX_ISBN13 = r'"isbn13":"([\dXx]+)"'
    REGEX_ISBN = r"ISBN-\d+:\s*([\w]+)"
    logging.debug(t("log.searching_isbn"))
    isbn_data = get_isbn_from_api(bookid=bookid)
    if isbn_data is None:
        logging.error(t("log.isbn_api_failed", book=bookid))
        return None
    if isbn_data:
        return isbn_data
    # Some editions have no ISBN registered on Skoob, so the book page is only
    # read when the browser fallback is enabled: the page is behind Cloudflare
    if not SKOOB_BROWSER_FALLBACK:
        logging.warning(t(
            "log.no_isbn",
            title=title or bookid,
            book=bookid,
            fallback=f"{configs.RED}SKOOB_BROWSER_FALLBACK=true{configs.RESET}"
        ))
        return {"isbn10": "", "isbn13": ""}
    logging.debug(t("log.isbn_from_page", book=bookid))
    page = BROWSER.get_book_page(bookid=bookid)
    isbn10_match = re.search(REGEX_ISBN10, page)
    isbn13_match = re.search(REGEX_ISBN13, page)
    if isbn10_match or isbn13_match:
        isbn10 = isbn10_match.group(1) if isbn10_match else ""
        isbn13 = isbn13_match.group(1) if isbn13_match else ""
        logging.debug(t("log.isbn_found", isbn10=isbn10, isbn13=isbn13))
        return {"isbn10": isbn10, "isbn13": isbn13}
    search = re.search(REGEX_ISBN, page)
    if not search:
        logging.warning(t("log.isbn_not_found", book=bookid))
        return {"isbn10": "", "isbn13": ""}
    isbn = search.group(1)
    logging.debug(t("log.isbn_found_single", digits=len(isbn), isbn=isbn))
    return {
        "isbn10": isbn if len(isbn) == 10 else "",
        "isbn13": isbn if len(isbn) == 13 else ""
    }


# Gets individual book infos
def get_book_infos(bookid) -> json:
    logging.debug(t("log.getting_book_info"))
    url = f"https://prd-api.skoob.com.br/api/v1/book/{bookid}/options"
    response = request_url(url=url, retries=SKOOB_API_RETRIES)
    if response is None:
        logging.error(t("log.options_failed", book=bookid))
        return {}
    try:
        return response.json()
    except ValueError:
        logging.error(t("log.options_no_json", book=bookid))
        return {}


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
    logging.info(t("log.fetching_profile"))
    json = request_url(url=bookshelf_url, params=params).json()
    return json


# Basically checks if all books have ISBN
# Otherwise, prints a list of missing ones to add manually later
def is_json_complete(json) -> bool:
    if not json:
        return None
    logging.info(t("log.integrity_check"))
    books_without_isbn = [
        (book["title"], book["edition_id"], book["ISBN"], book["ISBN13"])
        for book in json["books"] if book.get("ISBN") == "" and book.get("ISBN13") == ""
    ]
    if len(books_without_isbn) != 0:
        logging.warning(t("log.books_without_isbn", count=len(books_without_isbn)))
        for title, edition_id, isbn, isbn13 in books_without_isbn:
            print(t("report.book_line", title=title, edition=edition_id))
        return False
    else:
        logging.info(t("log.all_complete"))
        return True


# Returns the ISBN that identifies a book, preferring the 13 digits one
def isbn_key(book) -> str:
    return (book.get("ISBN13") or book.get("ISBN") or "").strip()


# Renders one value for the change report, keeping empty values readable
def format_change_value(value) -> str:
    if value is None or value == "":
        return t("report.empty")
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False)
    return str(value)


# Lists what changed in one record between the old file and the new data
# The fetch timestamp is left out: it changes on every refetch and hides the rest
def describe_book_changes(old, book) -> list:
    if old is None:
        return []
    changes = []
    for key in sorted(set(old) | set(book)):
        if key == "last_fetched_at":
            continue
        if old.get(key) != book.get(key):
            changes.append(f"{key}: {format_change_value(old.get(key))} -> {format_change_value(book.get(key))}")
    return changes


# Tells if a book record already has every information collected per book
# A book without ISBN stays incomplete on purpose: the API has no ISBN for that
# edition, so it is only looked up again after the retry window
def is_book_complete(book) -> bool:
    if not book:
        return False
    if not (book.get("ISBN") or book.get("ISBN13")):
        return False
    return all(key in book for key in ("reading_goal_year", "format", "reading_dates"))


# Tells if an incomplete book was already fetched inside the retry window
# Both answers were written, so an empty ISBN is the real answer for this edition
# and repeating the same two requests on every run only costs time
# A new edition on the bookshelf comes as a new record, which is fetched again
def was_recently_fetched(book) -> bool:
    fetched_at = book.get("last_fetched_at")
    if not fetched_at or SKOOB_RETRY_INCOMPLETE_DAYS <= 0:
        return False
    try:
        fetched = datetime.fromisoformat(fetched_at)
    except (TypeError, ValueError):
        return False
    if fetched.tzinfo is None:
        fetched = fetched.replace(tzinfo=timezone.utc)
    return datetime.now(timezone.utc) - fetched < timedelta(days=SKOOB_RETRY_INCOMPLETE_DAYS)


# Gets the ISBN and the options of one book and writes them into the record
# A failed request leaves the record untouched, so it stays incomplete and is
# tried again next run instead of freezing empty values as if they were answers
def fill_book_data(book) -> json:
    isbn_data = get_isbn(bookid=book['edition_id'], title=book.get('title', ''))
    if isbn_data is None:
        book.setdefault('ISBN', "")
        book.setdefault('ISBN13', "")
    else:
        book['ISBN'] = isbn_data['isbn10']
        book['ISBN13'] = isbn_data['isbn13']
    more_data = get_book_infos(bookid=book['edition_id'])
    if more_data:
        book['reading_goal_year'] = more_data.get('reading_goal_year')
        book['format'] = more_data.get('format')
        book['reading_dates'] = more_data.get('reading_dates')
    # Only a run where both answers arrived is dated: a failed request must be
    # tried again on the next run, not wait for the retry window
    if isbn_data is not None and more_data:
        book['last_fetched_at'] = datetime.now(timezone.utc).isoformat()
    return book


# Returns the edition id of a bookshelf item, also reading a nested edition
# A book without any of them cannot be fetched, so the caller skips it
def shelf_edition_id(book):
    edition_id = book.get("edition_id")
    if edition_id:
        return edition_id
    edition = book.get("edition")
    if isinstance(edition, dict):
        return edition.get("id")
    if isinstance(edition, (int, str)) and edition:
        return edition
    return None


# Tells the user what changed in the file, so a shelf edit is never silent
def report_database_changes(added, updated, removed):
    total = len(added) + len(updated) + len(removed)
    if total == 0:
        logging.info(t("log.no_changes"))
        print(t("report.no_changes"))
        return
    logging.info(t("log.changes_count", added=len(added), updated=len(updated), removed=len(removed)))
    print(t("report.changes_title", count=total))
    for title, edition_id in added:
        print(t("report.added", title=title, edition=edition_id))
    for title, edition_id, changes in updated:
        print(t("report.updated", title=title, edition=edition_id, changes="; ".join(changes)))
    for title, edition_id in removed:
        print(t("report.removed", title=title, edition=edition_id))


# Gets all information and builds the database in JSON format
# An existing file is updated instead of rebuilt: books already complete are kept
# without any request and only the missing ones are fetched again
# Books are matched by edition id and by ISBN, so a book whose edition changed on
# the website does not become a second copy of itself
def build_skoob_json() -> json:
    existing = load_json_file(SKOOB_JSON_DATA_FILE)
    existing_books = existing.get("books", []) if isinstance(existing, dict) else []
    old_by_edition = {}
    for old in existing_books:
        if old.get("edition_id"):
            old_by_edition.setdefault(old["edition_id"], old)

    # Fetch user profile and book list
    profile = get_profile()
    book_list = profile['items']
    logging.info(t("log.books_found", count=f"{configs.BLUE}{profile['total_items']}{configs.RESET}"))

    # Remove some keys
    keys_to_remove = {"cover_filename", "slug", "book_id"}
    clean_books = [
        {key: value for key, value in book.items() if key not in keys_to_remove}
        for book in book_list
    ]

    # An item without an edition id cannot be fetched and is left out of the file,
    # so a record that does not match the new bookshelf is dropped instead of
    # breaking the run
    shelf_books = []
    for book in clean_books:
        edition_id = shelf_edition_id(book)
        if not edition_id:
            logging.warning(t("log.skip_no_edition", title=book.get('title')))
            continue
        book["edition_id"] = edition_id
        shelf_books.append(book)

    # Books already in the file keep their data, the shelf fields are refreshed
    entries = []
    matched = set()
    to_fetch = []
    for book in shelf_books:
        old = old_by_edition.get(book['edition_id'])
        if old is not None and id(old) not in matched:
            matched.add(id(old))
            book = {**old, **book}
            if is_book_complete(old) or was_recently_fetched(old):
                entries.append(book)
                continue
        entries.append(book)
        to_fetch.append(book)

    logging.info(t("log.database_state", kept=len(entries) - len(to_fetch), to_fetch=len(to_fetch)))
    if to_fetch:
        logging.info(t("log.getting_infos"))
    for book in tqdm(to_fetch, desc=t("ui.processing_books"), unit=t("ui.unit_book")):
        fill_book_data(book)
        # Paces the requests to keep Skoob from blocking them
        if SKOOB_REQUEST_DELAY > 0:
            time.sleep(SKOOB_REQUEST_DELAY + random.uniform(0, 0.5))

    # Keeps one record per edition and per ISBN, in the order of the bookshelf
    books = []
    seen_editions = set()
    seen_isbns = {}
    for book in entries:
        edition_id = book.get('edition_id')
        if edition_id in seen_editions:
            logging.warning(t("log.duplicate_edition", edition=edition_id, title=book.get('title')))
            continue
        seen_editions.add(edition_id)
        isbn = isbn_key(book)
        if isbn and isbn in seen_isbns:
            logging.warning(t("log.duplicate_isbn", title=book.get('title'), isbn=isbn))
            continue
        if isbn:
            seen_isbns[isbn] = book
        books.append(book)

    # Every difference against the file loaded at the start is reported before save
    added = []
    updated = []
    removed = []
    for book in books:
        old = old_by_edition.get(book.get("edition_id"))
        if old is None:
            added.append((book.get("title"), book.get("edition_id")))
            continue
        changes = describe_book_changes(old, book)
        if changes:
            updated.append((book.get("title"), book.get("edition_id"), changes))
    new_editions = {book.get("edition_id") for book in books}
    for edition_id, old in old_by_edition.items():
        if edition_id not in new_editions:
            removed.append((old.get("title"), edition_id))

    if len(books) != profile["total_items"]:
        logging.warning(t("log.count_mismatch", shelf=profile['total_items'], database=len(books)))

    data = {
        "total_items": len(books),
        "user": {
            "email": EMAIL,
            "id": profile['user']['id'],
            "name": profile['user']['name'],
            "pagemeter": profile['user']['pagemeter'],
        },
        "books": books
    }

    logging.info(t("log.data_ready"))
    report_database_changes(added, updated, removed)
    is_json_complete(data)
    save_json_file(SKOOB_JSON_DATA_FILE, data=data)
    return data


# Converts timestamp to a YYYY/MM/DD date format
def convert_date(timestamp) -> str:
    if timestamp:
        return timestamp[:10].replace("-", "/")


# Gets json data and generate a csv file for goodreads
# WARNING: If file exists, it's going to be overwriten!
def build_goodreads_csv():
    skoob_data = build_skoob_json()
    books = skoob_data['books']

    logging.info(t("log.generating_csv"))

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

    logging.info(t("log.saving_file", file=f"{configs.GREEN}{GOODREADS_CSV_FILE}{configs.RESET}"))
    with open(GOODREADS_CSV_FILE, mode="w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        for book in goodreads_data:
            writer.writerow(book)
    logging.info(t("log.file_saved"))
    return


# --- USER INTERFACE ---
def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

# Asks the language before anything else, redrawing the screen like the main menu
def choose_language():
    while True:
        clear_screen()
        print("=" * 40)
        print(f"       {t('menu.title')}     ")
        print("=" * 40)
        print()
        for code, name in LANGUAGE_OPTIONS:
            print(f" [{code}] {name}")
        print()
        print("=" * 40)
        answer = input(LANGUAGE_PROMPT).strip().lower()
        if answer in ("", "1"):
            set_language("en")
            return
        if answer in ("2", "pt", "pt-br", "portugues", "português"):
            set_language("pt")
            return
        # Anything else redraws the same screen with the complaint in the chosen language
        clear_screen()
        print("=" * 40)
        print(f"       {t('menu.title')}     ")
        print("=" * 40)
        print()
        for code, name in LANGUAGE_OPTIONS:
            print(f" [{code}] {name}")
        print()
        print("=" * 40)
        print(t("lang.invalid"))

def main_menu():
    while True:
        clear_screen()
        print("=" * 40)
        print(f"       {t('menu.title')}     ")
        print("=" * 40)
        print()
        print(t("menu.user", email=f"{configs.BLUE}{EMAIL}{configs.RESET}"))
        print()
        print(t("menu.check_db"))
        print(t("menu.export"))
        print(t("menu.csv"))
        print(t("menu.both"))
        print(t("menu.exit"))
        print("=" * 40)

        try:
            option = int(input(t("menu.prompt")))
            if option == 1:
                check_database()
            elif option == 2:
                generate_skoob_json()
            elif option == 3:
                generate_csv_goodreads()
            elif option == 4:
                export_library_and_csv()
            elif option == 0:
                print(t("menu.exiting"))
                break
            else:
                input("\n" + t("menu.invalid"))
        except ValueError:
            input("\n" + t("menu.not_number"))

def check_database():
    clear_screen()
    print(t("ui.check_title"))
    print("")
    is_json_complete(load_json_file(filename=SKOOB_JSON_DATA_FILE))
    input(t("ui.press_enter_menu"))

def generate_skoob_json():
    clear_screen()
    print(t("ui.export_title"))
    print("")
    logging.info(t("log.starting_export", email=f"{configs.BLUE}{EMAIL}{configs.RESET}"))
    build_skoob_json()
    input(t("ui.press_enter_menu"))

def generate_csv_goodreads():
    clear_screen()
    print(t("ui.csv_title"))
    print("")
    logging.info(t("log.exporting_goodreads"))
    build_goodreads_csv()
    input(t("ui.press_enter_menu"))

def export_library_and_csv():
    clear_screen()
    print(t("ui.both_title"))
    print("")
    logging.info(t("log.starting_export", email=f"{configs.BLUE}{EMAIL}{configs.RESET}"))
    logging.info(t("log.exporting_goodreads"))
    # build_goodreads_csv() builds the JSON first, so the shelf is exported only once
    build_goodreads_csv()
    input(t("ui.press_enter_menu"))

# --- MAIN FUNCTION ---
if __name__ == "__main__":
    try:
        # The language comes first, so every message below it is already translated
        choose_language()
        if PACKAGED_ENV_ERROR is not None:
            print(t("frozen.env_error", err=PACKAGED_ENV_ERROR))
            exit(1)
        if PACKAGED_FIRST_RUN:
            print(t("frozen.env_created"))
            print(t("frozen.env_fill"))
            exit(0)
        check_config_status()
        main_menu()
    finally:
        # A packaged build keeps the console open, so a double click shows the last message
        if getattr(sys, "frozen", False):
            wait_before_closing()


# TODO
# Solve all TODOs
# Improvements
# Bugbounty and Bugfix
# Refactor the README and the installation steps
