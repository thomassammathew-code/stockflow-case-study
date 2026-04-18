# StockFlow Backend Case Study

## Part 1: Code Review & Fix
- Fixed validation issues
- Ensured SKU uniqueness
- Added transaction handling
- Improved error handling

## Part 2: Database Design
- Supports multi-warehouse inventory
- Tracks inventory changes
- Handles suppliers and bundles

## Part 3: Low Stock Alerts API
- Filters low stock products
- Considers recent sales
- Includes supplier details

## Assumptions
- Recent sales = last 30 days
- Fixed threshold = 20
- SKU is globally unique

## Design Considerations

- Used database constraints as source of truth 
- Prevented partial writes using transactions
- Designed inventory as separate table to support multi-warehouse
- Added indexes for query performance
- Avoided N+1 query problem in API implementation

## Trade-offs

- Used fixed threshold for simplicity 
- Sales aggregation done at query time