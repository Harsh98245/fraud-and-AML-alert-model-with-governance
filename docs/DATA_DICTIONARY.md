# Data Dictionary

| Table/column | Meaning | Example | Source |
|---|---|---|---|
| transaction_id | Unique synthetic transaction identifier | T000000001 | Generator |
| customer_id | Unique synthetic customer identifier | C0000001 | Generator/customer table |
| timestamp | UTC transaction time | 2026-01-01T10:30:00Z | Generator |
| amount | Transaction amount | 125.50 | Generator |
| merchant_category | Merchant type | grocery | Generator |
| channel | Transaction channel | pos, online, atm, transfer | Generator |
| country | Two-letter synthetic country code | CA | Generator |
| device_id | Synthetic device identifier | D001 | Generator |
| is_new_device | Device differs from usual customer device | false | Generator |
| customer_segment | Synthetic fairness group A/B/C | A | Customer table |
| region | Synthetic region fairness group | North | Customer table |
| is_fraud | Fraud training label | 0 or 1 | Generator |
| is_suspicious_aml | Separate AML structuring label | 0 or 1 | Generator |
| typical_amount | Customer's usual amount | 75.00 | Customer table |
| usual_country | Customer's usual country | CA | Customer table |
| amount_ratio | Transaction amount divided by usual amount | 8.2 | Features |
| txn_10m | Strictly prior transactions in 10 minutes | 6 | Features |
| is_foreign_country | Country differs from usual country | 1 | Features |
