"""
Customer Churn Analysis (Exploratory)
Client: MunchBox (subscription snack service)
Delivered: May 2024
Fee: $25

Goal: Identify at-risk customers using behavioral patterns (no ML) 
and provide actionable segments for retention.
"""

import pandas as pd
import numpy as np
from datetime import datetime

# ---------- 1. Load & Clean ----------
df = pd.read_csv('customer_data.csv')
df.dropna(how='all', inplace=True)

# Convert date columns
df['SignupDate'] = pd.to_datetime(df['SignupDate'], errors='coerce')
df['LastOrderDate'] = pd.to_datetime(df['LastOrderDate'], errors='coerce')

# Fix numeric columns
df['TotalSpent'] = pd.to_numeric(df['TotalSpent'], errors='coerce')
df['DaysSinceLastOrder'] = pd.to_numeric(df['DaysSinceLastOrder'], errors='coerce')
df['Complaints'] = pd.to_numeric(df['Complaints'], errors='coerce')
df['Complaints'] = df['Complaints'].clip(lower=0)  # fix negative complaints

# Fill missing spent with median
df['TotalSpent'].fillna(df['TotalSpent'].median(), inplace=True)
df['DaysSinceLastOrder'].fillna(df['DaysSinceLastOrder'].median(), inplace=True)

# ---------- 2. Create Churn Flags ----------
# Already have Churned, but we'll also create risk segments
conditions = [
    df['DaysSinceLastOrder'] > 90,
    (df['DaysSinceLastOrder'] > 60) & (df['TotalOrders'] <= 2),
    (df['Complaints'] >= 2)
]
choices = ['High Risk', 'Medium Risk', 'At Risk']
df['RiskSegment'] = np.select(conditions, choices, default='Low Risk')

# ---------- 3. Summaries ----------
risk_summary = df.groupby('RiskSegment').agg(
    Customers=('CustomerID', 'count'),
    AvgDaysSinceLast=('DaysSinceLastOrder', 'mean'),
    AvgSpent=('TotalSpent', 'mean'),
    TotalChurned=('Churned', 'sum')
).reset_index()

top_at_risk = df[df['RiskSegment'] != 'Low Risk'].sort_values('DaysSinceLastOrder', ascending=False).head(10)

# ---------- 4. Write Report ----------
with pd.ExcelWriter('Churn_Report.xlsx', engine='xlsxwriter') as writer:
    df.to_excel(writer, sheet_name='Cleaned Data', index=False)
    risk_summary.to_excel(writer, sheet_name='Risk Summary', index=False)
    top_at_risk.to_excel(writer, sheet_name='Top At-Risk Customers', index=False)

    workbook = writer.book

    # Chart: Risk segments bar
    chart = workbook.add_chart({'type': 'bar'})
    chart.add_series({
        'name': 'Customers',
        'categories': f'=Risk Summary!$A$2:$A$5',
        'values': f'=Risk Summary!$B$2:$B$5',
    })
    chart.set_title({'name': 'Customers by Risk Segment'})
    writer.sheets['Risk Summary'].insert_chart('D2', chart)

print(f"Report saved as Churn_Report.xlsx")
print(f"High Risk customers: {len(df[df['RiskSegment'] == 'High Risk'])}")
print(f"Medium Risk: {len(df[df['RiskSegment'] == 'Medium Risk'])}")
print(f"At Risk (complaints): {len(df[df['RiskSegment'] == 'At Risk'])}")
