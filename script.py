# ✅ Google Drive
from playwright.sync_api import sync_playwright
from datetime import datetime
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

FOLDER_ID = "TU_WKLEJ_ID_FOLDERU"

URL = "https://hydro.imgw.pl/#/list/hydro?rpp=20&pf=0&c=229&cols=c,n,r,ic,csv,csd,tc,wv,dtw,dta,mdf,av"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(accept_downloads=True)
    page = context.new_page()

    page.goto(URL)

    page.wait_for_selector("table", timeout=120000)
    page.wait_for_timeout(5000)

    download_icon = page.locator("span.pi.pi-download")
    button = download_icon.first.locator("xpath=ancestor::button")

    today = datetime.now().strftime("%Y.%m.%d")
    filename = f"{today}_RaportIMGW.csv"

    with page.expect_download() as download_info:
        button.click(force=True)

    download = download_info.value
    download.save_as(filename)

    browser.close()

# ✅ GOOGLE DRIVE (OAuth)

creds = Credentials.from_authorized_user_file(
    "token.json",
    ["https://www.googleapis.com/auth/drive.file"]
)

service = build("drive", "v3", credentials=creds)

file_metadata = {
    "name": filename,
    "parents": [FOLDER_ID]
}

media = MediaFileUpload(filename, mimetype="text/csv")

file = service.files().create(
    body=file_metadata,
    media_body=media,
    fields="id"
).execute()

print("Plik wysłany:", file.get("id"))
