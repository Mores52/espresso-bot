import gspread
from oauth2client.service_account import ServiceAccountCredentials

scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/spreadsheets",
         "https://www.googleapis.com/auth/drive.file", "https://www.googleapis.com/auth/drive"]

creds = ServiceAccountCredentials.from_json_keyfile_name("service_account.json", scope)
client = gspread.authorize(creds)

sheet_url = "https://docs.google.com/spreadsheets/d/1KuSeIz6H0jnkltbFsW6jGpwflKNsS7y2AkMxWMcU6jg"
spreadsheet = client.open_by_url(sheet_url)

def get_city_sheet(city):
    try:
        return spreadsheet.worksheet(city)
    except Exception as e:
        print(f"Ошибка при получении вкладки: {e}")
        return None

def get_profile_data(city, roast_date):
    sheet = get_city_sheet(city)
    data = sheet.get_all_records()
    for row in data:
        if row.get("Дата обжарки") == roast_date:
            return {
                "Коридор Входа": row.get("Коридор Входа", ""),
                "Коридор Выхода": row.get("Коридор Выхода", ""),
                "Время экстракции": row.get("Время экстракции", ""),
                "Описание вкуса": row.get("Описание вкуса", ""),
                "Рекомендации": row.get("Рекомендации", "")
            }

    return None

def get_suggestion_sheet():
    try:
        spreadsheet = client.open_by_url(sheet_url)
        return spreadsheet.worksheet("Предложения")
    except Exception as e:
        print(f"Ошибка при получении вкладки 'Предложения': {e}")
        return None

def write_suggestion(suggestion_row):
    sheet = get_suggestion_sheet()
    if not sheet:
        return
    try:
        sheet.append_row(suggestion_row)
    except Exception as e:
        print(f"Ошибка при записи в 'Предложения': {e}")

def write_profile_data(city, roast_date, text):
    sheet = get_city_sheet(city)
    if not sheet:
        return
    try:
        parts = [x.strip() for x in text.split(',')]
        sheet.append_row([roast_date] + parts)
    except Exception as e:
        print(f"Ошибка при записи: {e}")

