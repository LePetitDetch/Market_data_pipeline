-- Fails on impossible prices: the low must be positive and below every other
-- price of the day, and the high must be above every other price of the day.
select *
from {{ ref('stg_prices') }}
where low_price <= 0
   or low_price > least(open_price, close_price)
   or high_price < greatest(open_price, close_price)
   or volume < 0