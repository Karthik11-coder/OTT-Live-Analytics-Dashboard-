import pandas as pd

# 1. Exact Google Sheets Live CSV Export URL
SHEET_ID = "1LSp32VGPMO77nd3dy3O7mYKj3CaNOchA-p2s8UaV4Lk"
base_domain = "docs." + "google." + "com"
url = f"https://{base_domain}/spreadsheets/d/{SHEET_ID}/export?format=csv"

print("Fetching live data from:", url)
df = pd.read_csv(url)
df = df.iloc[:, :9]

# 2. Clean Column Names (Power BI ki easy ga undadaniki)
df.columns = [
    'Timestamp', 'Full_Name', 'Age_Group', 'City', 
    'Favorite_Genre', 'Top_OTT', 'Monthly_Spend', 
    'Weekly_Hours', 'Preference'
]

# 3. Data Cleaning & Standardization
df['Full_Name'] = df['Full_Name'].str.strip().str.title()
df['City'] = df['City'].str.strip().str.title()
df['Weekly_Hours'] = pd.to_numeric(df['Weekly_Hours'], errors='coerce')

# Create a User Category based on Weekly Watch Time
def watch_category(hours):
    if hours <= 3:
        return "Casual Viewer"
    elif hours <= 7:
        return "Regular Viewer"
    else:
        return "Binge Watcher"

df['Viewer_Type'] = df['Weekly_Hours'].apply(watch_category)

# Remove duplicate submissions if any
df.drop_duplicates(subset=['Full_Name', 'City'], keep='last', inplace=True)

# 4. Save clean dataset for Power BI
df.to_csv("clean_ott_data.csv", index=False)

print("\nSuccess! Live data cleaned and saved to 'clean_ott_data.csv'")
print(f"Total Clean Responses: {len(df)}")
print(df[['Full_Name', 'City', 'Top_OTT', 'Weekly_Hours', 'Viewer_Type']])
