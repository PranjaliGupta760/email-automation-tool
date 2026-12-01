import pandas as pd

df = pd.read_csv('data/master_data.csv')

for idx in [400, 800, 1200, 1800]:
    df.at[idx, 'email_body'] = ''
    df.at[idx, 'company_research'] = ''
    df.at[idx, 'email_subject'] = ''

df.to_csv('data/master_data.csv', index=False)
print("Cleared rows 400, 800, 1200, 1800.")