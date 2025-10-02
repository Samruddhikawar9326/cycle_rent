def send_admin_notification(subject, message):
    # Email to all admins
    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        settings.ADMIN_CONTACT_EMAILS,
        fail_silently=False,
    )

    # SMS to all admins
    for number in settings.ADMIN_CONTACT_NUMBERS:
        send_booking_sms(number, message)
