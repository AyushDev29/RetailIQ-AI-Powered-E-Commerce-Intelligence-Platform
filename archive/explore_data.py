import pandas as pd
import numpy as np

# Load the dataset
df = pd.read_excel('online_retail_II.xlsx')

# Display basic info
print('Dataset Shape:', df.shape)
print('\nColumn Names and Types:')
print(df.dtypes)
print('\nFirst 5 rows:')
print(df.head())
print('\nBasic Statistics:')
print(df.describe())
print('\nMissing Values:')
print(df.isnull().sum())
print('\nDate Range:')
print('From:', df['InvoiceDate'].min())
print('To:', df['InvoiceDate'].max())
print('\nUnique Products:', df['Description'].nunique())
print('\nUnique Customers:', df['Customer ID'].nunique())
