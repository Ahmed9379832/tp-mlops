# Etape 3 : simule une nouvelle collecte, les montants augmentent de 30 %
import pandas as pd
df = pd.read_csv('data/transactions.csv')
df['montant'] = (df['montant'] * 1.3).round(2)
df.to_csv('data/transactions.csv', index=False)
print('donnees v2 ecrites : montants x 1.3')
