"""
Email service integrations (SendGrid, SMTP, etc.)
"""
import logging
from typing import Optional, Dict, Any
from config import settings

logger = logging.getLogger(__name__)


class EmailService:
    """
    Unified email service interface
    """
    
    def __init__(self):
        self.provider = "sendgrid" if settings.sendgrid_api_key else "smtp"
    
    def send(
        self,
        to_email: str,
        subject: str,
        body: str,
        from_email: Optional[str] = None,
        reply_to: Optional[str] = None,
        attachments: Optional[list] = None
    ) -> Dict[str, Any]:
        """
        Send email through configured provider
        """
        logger.info(f"Sending email to {to_email} via {self.provider}")
        
        try:
            if self.provider == "sendgrid":
                return self._send_sendgrid(to_email, subject, body, from_email, attachments)
            else:
                return self._send_smtp(to_email, subject, body, from_email)
        except Exception as e:
            logger.error(f"Email send failed: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _send_sendgrid(
        self,
        to_email: str,
        subject: str,
        body: str,
        from_email: Optional[str] = None,
        attachments: Optional[list] = None
    ) -> Dict[str, Any]:
        """Send via SendGrid"""
        from sendgrid import SendGridAPIClient
        from sendgrid.helpers.mail import Mail, Attachment, FileContent, FileName, FileType, Disposition
        import base64
        
        from_email = from_email or settings.email_from
        
        message = Mail(
            from_email=from_email,
            to_emails=to_email,
            subject=subject,
            html_content=body.replace('\n', '<br>')
        )
        
        # Add attachments if provided
        if attachments:
            for attachment in attachments:
                encoded = base64.b64encode(attachment['content']).decode()
                attached_file = Attachment(
                    FileContent(encoded),
                    FileName(attachment['filename']),
                    FileType(attachment.get('type', 'application/pdf')),
                    Disposition('attachment')
                )
                message.add_attachment(attached_file)
        
        sg = SendGridAPIClient(settings.sendgrid_api_key)
        response = sg.send(message)
        
        return {
            "success": True,
            "status_code": response.status_code,
            "message_id": response.headers.get('X-Message-Id')
        }
    
    def _send_smtp(
        self,
        to_email: str,
        subject: str,
        body: str,
        from_email: Optional[str] = None
    ) -> Dict[str, Any]:
        """Send via SMTP"""
        import smtplib
        from email.mime.text import MIMEText
        from email.mime.multipart import MIMEMultipart
        
        from_email = from_email or settings.email_from
        
        msg = MIMEMultipart('alternative')
        msg['From'] = from_email
        msg['To'] = to_email
        msg['Subject'] = subject
        
        html_body = body.replace('\n', '<br>')
        msg.attach(MIMEText(body, 'plain'))
        msg.attach(MIMEText(html_body, 'html'))
        
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as server:
            server.starttls()
            if settings.smtp_user and settings.smtp_password:
                server.login(settings.smtp_user, settings.smtp_password)
            server.send_message(msg)
        
        return {
            "success": True,
            "message": "Email sent via SMTP"
        }
    
    def track_open(self, message_id: str) -> bool:
        """Track email open event"""
        logger.info(f"Email opened: {message_id}")
        # Implement tracking logic
        return True
    
    def track_click(self, message_id: str, link: str) -> bool:
        """Track email click event"""
        logger.info(f"Link clicked in {message_id}: {link}")
        # Implement tracking logic
        return True

