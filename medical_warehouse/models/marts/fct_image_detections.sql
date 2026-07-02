with detections as (

    select *
    from raw.image_detections

),

messages as (

    select *
    from {{ ref('fct_messages') }}

),

channels as (

    select *
    from {{ ref('dim_channels') }}

),

dates as (

    select *
    from {{ ref('dim_dates') }}

)

select

    d.message_id,

    c.channel_key,

    dt.date_key,

    d.detected_object as detected_class,

    d.confidence_score,

    d.image_category

from detections d

left join messages m
    on cast(d.message_id as integer) = m.message_id

left join channels c
    on m.channel_key = c.channel_key

left join dates dt
    on m.date_key = dt.date_key