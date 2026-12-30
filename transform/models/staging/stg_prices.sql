with source as (

    select * from {{ source('raw', 'time_series') }}

),

typed as (

    select
        symbol,
        cast(datetime as date)            as trading_date,
        cast(open   as decimal(18, 4))    as open_price,
        cast(high   as decimal(18, 4))    as high_price,
        cast(low    as decimal(18, 4))    as low_price,
        cast(close  as decimal(18, 4))    as close_price,
        cast(volume as bigint)            as volume,
        currency,
        exchange,
        ingestion_date,
        loaded_at

    from source

),

deduplicated as (

    -- Keep only the most recent extraction of each stock and trading day.
    select *
    from typed
    qualify row_number() over (
        partition by symbol, trading_date
        order by ingestion_date desc, loaded_at desc
    ) = 1

)

select * from deduplicated