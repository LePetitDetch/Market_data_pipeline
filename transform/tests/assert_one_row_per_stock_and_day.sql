-- Fails if a stock has more than one row for the same trading day.
select symbol, trading_date, count(*) as nb_rows
from {{ ref('stg_prices') }}
group by symbol, trading_date
having count(*) > 1