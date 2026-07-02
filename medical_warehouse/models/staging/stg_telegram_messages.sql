{{ config(materialized='view') }}

select
    message_id,
    channel_name,

    cast(message_date as timestamp) as message_date,

    message_text,

    length(coalesce(message_text, '')) as message_length,

    cast(views as integer) as views,

    cast(forwards as integer) as forwards,

    has_media,

    case
        when has_media = true then true
        else false
    end as has_image

from raw.telegram_messages

where message_text is not null
  and trim(message_text) <> ''
