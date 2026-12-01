import pandas as pd

df = pd.read_csv('data/master_data.csv')
print(df.loc[[0, 400, 800, 1200, 1800], ['Name', 'email_body', 'company_research']].to_string())