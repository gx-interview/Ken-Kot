import pandas as pd
import numpy as np

pd.set_option('display.max_rows', None)
pd.set_option('display.max_columns', None)
pd.set_option('display.width', 1000)

df = pd.read_csv('source.csv')

# Parse datetime and change to UTC+6
df['Datetime'] = pd.to_datetime(df['Datetime'], utc=True)
df['Datetime'] = df['Datetime'].dt.tz_convert('UTC+06:00')

# Filter out ProductA and create product_price_a for later merge
product_a_df = df[df['Name'] == 'ProductA'].copy()
product_a_df['total'] = df['Amount'] * df['Price']
product_a_df['product_price_a'] = product_a_df['Price']

# Filter out ProductB and merge product_a_df for diff calculation
product_b_df = df[df['Name'] == 'ProductB']
product_b_df = pd.merge(product_a_df[['Datetime', 'product_price_a']], product_b_df, on='Datetime')

# Calculate diff and total
product_b_df['diff'] = product_b_df['Price'] - product_b_df['product_price_a']
product_b_df['total'] = product_b_df['diff'] * product_b_df['Amount']
product_b_df = product_b_df[['Name', 'Datetime', 'Amount', 'Price', 'Purity', 'total']]

# Concat the result
combine_df = pd.concat([product_a_df, product_b_df], axis=0, ignore_index=True)
combine_df = combine_df.drop(columns=['product_price_a'])

# Apply Purity Discount (*0.75 if Impure)
combine_df['total'] = np.where(combine_df['Purity'] == 'Impure', combine_df['total'] * 0.75, combine_df['total'])
print(combine_df)

combine_df.to_csv('result.csv', index=False)
