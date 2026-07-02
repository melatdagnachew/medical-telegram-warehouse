select
    message_id,
    channel_name,
    message_date,
    message_text,
    length(message_text) as message_length,
    views,
    forwards,
    has_media
from raw.telegram_messages