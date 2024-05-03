import pandas as pd
import numpy as np
from datetime import datetime, timedelta

np.random.seed(123)
n = 200

customer_ids = [f"CUST{str(i).zfill(4)}" for i in range(1, n+1)]
signup_dates = [datetime(2022, 1, 1) + timedelta(days=np.random.randint(0, 800)) for _ in range(n)]
last_order_dates = []
total_orders = []
total_spent = []
days_since_signup = []
days_since_last = []
churned = []  # we'll compute based on inactivity

for i in range(n):
    days_active = (datetime(2024, 5, 31) - signup_dates[i]).days
    days_since_signup.append(days_active)
    # total orders roughly based on active days
    orders = max(0, int(np.random.normal(days_active/30, days_active/60)))
    total_orders.append(orders)
    spent = round(orders * np.random.uniform(15, 50), 2)
    total_spent.append(spent)
    # last order: usually within last 90 days, but sometimes much longer ago
    if np.random.random() < 0.3:
        last_order = datetime(2024, 5, 31) - timedelta(days=np.random.randint(60, 180))
    else:
        last_order = datetime(2024, 5, 31) - timedelta(days=np.random.randint(1, 60))
    last_order_dates.append(last_order)
    days_last = (datetime(2024, 5, 31) - last_order).days
    days_since_last.append(days_last)
    # churn if no order in 90+ days OR orders=0
    if days_last > 90 or orders == 0:
        churned.append(1)
    else:
        churned.append(0)

# Add a few complaints column
complaints = np.random.poisson(lam=0.3, size=n)

df = pd.DataFrame({
    'CustomerID': customer_ids,
    'SignupDate': signup_dates,
    'DaysSinceSignup': days_since_signup,
    'TotalOrders': total_orders,
    'TotalSpent': total_spent,
    'LastOrderDate': last_order_dates,
    'DaysSinceLastOrder': days_since_last,
    'Complaints': complaints,
    'Churned': churned
})

# Introduce mess: missing values, negative complaints, blank rows
df.loc[np.random.choice(df.index, 5), 'TotalSpent'] = np.nan
df.loc[np.random.choice(df.index, 3), 'DaysSinceLastOrder'] = np.nan
df.loc[np.random.choice(df.index, 2), 'Complaints'] = -1  # impossible
df = pd.concat([df, pd.DataFrame([['', '', '', '', '', '', '', '', '']], columns=df.columns)], ignore_index=True)

df.to_csv('customer_data.csv', index=False)
print(f"Generated customer_data.csv with {len(df)-1} rows + 1 blank.")
