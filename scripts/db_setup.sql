-- 1. We create the Dimension Table (SCD Type 2)
-- We should use 'start_date' and 'end_date' to track history
CREATE TABLE dim_customers (
    customer_key INTEGER PRIMARY KEY, -- Surrogate Key
    customer_id TEXT,                 -- Original ID from CRM
    name TEXT,
    plan_name TEXT,
    status TEXT,
    start_date DATE,
    end_date DATE,
    is_current BOOLEAN                -- TRUE if this is their latest plan
);

-- 2. We create the Fact Table
-- It will hold the numbers and links back to the dimensions
CREATE TABLE fact_billing (
    bill_id TEXT PRIMARY KEY,
    customer_key INTEGER,             -- Link back to dim_customers
    amount DECIMAL(10,2),
    bill_date DATE,
    FOREIGN KEY (customer_key) REFERENCES dim_customers(customer_key)
);