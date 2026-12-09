import os

from twilio.rest import Client

def send_whatsapp_message(to_number, message, media_url=None):
    account_sid = os.environ.get("TWILIO_ACCOUNT_SID", "")
    auth_token = os.environ.get("TWILIO_AUTH_TOKEN", "")
    from_whatsapp_number = os.environ.get("TWILIO_WHATSAPP_FROM", "whatsapp:+14155238886")  # e.g. whatsapp:+14155238886 (Twilio sandbox)

    client = Client(account_sid, auth_token)

    to_whatsapp_number = f"whatsapp:{to_number}"

    try:
        if media_url:
            msg = client.messages.create(
                body=message,
                from_=from_whatsapp_number,
                to=to_whatsapp_number,
                media_url=[media_url]
            )
        else:
            msg = client.messages.create(
                body=message,
                from_=from_whatsapp_number,
                to=to_whatsapp_number
            )

        # 🔍 Immediately check message status
        status = msg.status
        print(f"Message sent to {to_number}: Status = {status}")

        return msg.sid, status

    except Exception as e:
        print(f"Error sending to {to_number}: {e}")
        return None, "failed"
