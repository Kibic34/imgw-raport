from playwright.sync_api import sync_playwright
from datetime import datetime

# ✅ Google Drive
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

# ✅ ID folderu
FOLDER_ID = "1WRZ0IQE9VpAmTZ3wJcQpCY6veueyhjDq"

URL = "https://hydro.imgw.pl/#/list/hydro?rpp=20&pf=0&c=229&cols=c,n,r,ic,csv,csd,tc,wv,dtw,dta,mdf,av"

# =========================
# ✅ POBIERANIE CSV
# =========================

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(accept_downloads=True)
    page = context.new_page()

    page.goto(URL, timeout=60000)

    page.wait_for_selector("table", timeout=120000)
    page.wait_for_timeout(5000)

    download_icon = page.locator("span.pi.pi-download")

    if download_icon.count() == 0:
        raise Exception("Nie znaleziono przycisku CSV!")

    button = download_icon.first.locator("xpath=ancestor::button")

    # ✅ nazwa pliku
    today = datetime.now().strftime("%Y.%m.%d")
    filename = f"{today}_RaportIMGW.csv"

    with page.expect_download() as download_info:
        button.click(force=True)

    download = download_info.value
    download.save_as(filename)

    browser.close()

# =========================
# ✅ GOOGLE DRIVE (OAuth)
# =========================

SCOPES = ["https://www.googleapis.com/auth/drive.file"]

creds = service_account.Credentials.from_service_account_file(
    "credentials.json",
    scopes=SCOPES
)

print("SERVICE ACCOUNT:")
print(creds.service_account_email)

service = build("drive", "v3", credentials=creds)

folder = service.files().get(
    fileId=FOLDER_ID,
    supportsAllDrives=True,
    fields="id,name"
).execute()

print("FOLDER:")
print(folder)

results = service.files().list(
    pageSize=100,
    supportsAllDrives=True,
    includeItemsFromAllDrives=True,
    fields="files(id,name,mimeType)"
).execute()

print("=== WIDOCZNE ZASOBY ===")
print(results)
print("=======================")

file_metadata = {
    "name": filename,
    "parents": [FOLDER_ID]
}

media = MediaFileUpload(filename, mimetype="text/csv")

file = service.files().create(
    body=file_metadata,
    media_body=media,
    fields="id",
    supportsAllDrives=True
).execute()

print(f"✅ Wysłano na Google Drive: {file.get('id')}")
