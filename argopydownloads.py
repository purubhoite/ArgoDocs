from pathlib import Path
import requests
from argopy import ArgoDocs

DOWNLOAD_DIR = Path("argo_docs")
DOWNLOAD_DIR.mkdir(exist_ok=True)

# Remove duplicate IDs from the catalogue
docs = ArgoDocs().list.drop_duplicates(subset="id")

print(f"Found {len(docs)} unique documents\n")

session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0"
})

for _, row in docs.iterrows():
    doc_id = int(row["id"])

    try:
        doc = ArgoDocs(doc_id)

        pdf_url = doc.pdf
        title = row["title"]

        print(f"Downloading: {title}")

        filename = "".join(
            c if c.isalnum() or c in " ._-" else "_"
            for c in title
        ).strip()

        filepath = DOWNLOAD_DIR / f"{filename}.pdf"

        if filepath.exists():
            print("  Already exists\n")
            continue

        response = session.get(pdf_url, stream=True, timeout=60)
        response.raise_for_status()

        with open(filepath, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)

        print("  Done\n")

    except Exception as e:
        print(f"  Failed: {e}\n")

print("All downloads finished!")