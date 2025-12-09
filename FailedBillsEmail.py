import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
def send_failure_email(failed_consumers):
    """Send an email with the list of consumers whose bills were not processed."""
    # Email configurations
    sender_email = "itdevelopment@yeshshree.com"
    receiver_email = "itdevelopment@yeshshree.com"
    subject = "MSEB Bill Processing Failure - Unprocessed Consumers"
    smtp_server = "smtp.example.com"
    smtp_port = 587  # Use 465 for SSL or 587 for TLS
    smtp_user = "your-email@example.com"
    smtp_password = "your-email-password"

    # Format the consumer numbers into a message
    consumer_list = "\n".join([str(consumer['consumer_no']) for consumer in failed_consumers])
    message = f"Hello,\n\nThe following consumer numbers were not processed:\n\n{consumer_list}\n\nBest regards,\nYour System"

    # Create the email
    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = receiver_email
    msg['Subject'] = subject
    msg.attach(MIMEText(message, 'plain'))

    try:
        # Connect to the SMTP server and send the email
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()  # Start TLS encryption
            server.login(smtp_user, smtp_password)
            server.sendmail(sender_email, receiver_email, msg.as_string())
        print("✅ Email sent successfully.")
    except Exception as e:
        print(f"❌ Failed to send email: {str(e)}")
