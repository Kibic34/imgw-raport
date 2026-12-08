# =========================
# ✅ GOOGLE DRIVE (Service Account)
# =========================

SCOPES = ["https://www.googleapis.com/auth/drive.file"]

creds = service_account.Credentials.from_service_account_file(
    "credentials.json",
    scopes=SCOPES
)

print("SERVICE ACCOUNT:")
print(creds.service_account_email)

service = build("drive", "v3", credentials=creds)

# ✅ TEST - pokaż wszystkie zasoby widoczne dla Service Account
results = service.files().list(
    pageSize=100,
    supportsAllDrives=True,
    includeItemsFromAllDrives=True,
    fields="files(id,name,mimeType)"
).execute()

print("=== WIDOCZNE ZASOBY ===")
print(results)
print("=======================")

# ✅ TEST - sprawdź czy folder jest widoczny
folder = service.files().get(
    fileId=FOLDER_ID,
    supportsAllDrives=True,
    fields="id,name"
).execute()

print("=== FOLDER ===")
print(folder)
print("==============")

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
