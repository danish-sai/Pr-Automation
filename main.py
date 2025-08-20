from scraper import collect_journalists_emails
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import matplotlib.pyplot as plt
from matplotlib.widgets import TextBox, Button

# --- Variables for user input ---
search_query = None
niche_name = None

# --- Callback when submit button is clicked ---
def submit(event):
    global search_query, niche_name

    search_query = tb_query.text.strip()
    niche_name = tb_niche.text.strip()

    if not search_query or not niche_name:
        print("❌ Please provide both search query and niche.")
        return

    plt.close()  # close UI after submit

# --- Create matplotlib UI ---
fig, ax = plt.subplots(figsize=(6, 3))
plt.subplots_adjust(bottom=0.4)
ax.axis("off")

# Text input fields
ax_query = plt.axes([0.25, 0.7, 0.6, 0.1])  # [left, bottom, width, height]
tb_query = TextBox(ax_query, "Search Query: ", initial="")

ax_niche = plt.axes([0.25, 0.5, 0.6, 0.1])
tb_niche = TextBox(ax_niche, "Niche/Industry: ", initial="")

# Submit button
ax_submit = plt.axes([0.4, 0.2, 0.2, 0.1])
btn_submit = Button(ax_submit, "Submit")
btn_submit.on_clicked(submit)

plt.show()

# --- After UI input, continue with your existing logic ---
if not search_query or not niche_name:
    exit()

# --- Google Sheets setup ---
scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", scope)
client = gspread.authorize(creds)

spreadsheet_name = "Journalist Outreach"
try:
    spreadsheet = client.open(spreadsheet_name)
except gspread.SpreadsheetNotFound:
    raise Exception(f"Spreadsheet '{spreadsheet_name}' not found. Share it with service account.")

# --- Check or create worksheet for niche ---
try:
    sheet = spreadsheet.worksheet(niche_name)
except gspread.WorksheetNotFound:
    sheet = spreadsheet.add_worksheet(title=niche_name, rows="1000", cols="20")
    sheet.append_row(["Niche", "Query", "URL", "Name", "Role/Beat", "Email", "LinkedIn", "Country", "Notes"])

# --- Get existing URLs to avoid duplicates ---
existing_data = sheet.get_all_records()
existing_urls = [row["URL"] for row in existing_data]

# --- Scrape data ---
print(f"🔍 Collecting results for: {search_query} (Niche: {niche_name})")
results = collect_journalists_emails(search_query)

# --- Append only new entries ---
for r in results:
    if r["url"] not in existing_urls:
        sheet.append_row([
            niche_name,
            r["query"],
            r["url"],
            r["name"],
            r["role"],
            ", ".join(r["emails"]),
            ", ".join(r["linkedin"]),
            r["country"],
            r["notes"]
        ])

print("✅ All data saved to Google Sheets, organized by niche, with full contact fields and no duplicates!")
