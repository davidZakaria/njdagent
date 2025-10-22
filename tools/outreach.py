"""
Email and messaging outreach tools
"""
import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
from datetime import datetime
from config import settings
from database import db_manager
from models.conversation import MessageDB, ConversationDB, MessageRole, MessageChannel
import uuid

logger = logging.getLogger(__name__)


class EmailOutreach:
    """
    Handle email outreach to leads
    """
    
    def __init__(self):
        self.from_email = settings.email_from
        self.smtp_host = settings.smtp_host
        self.smtp_port = settings.smtp_port
        self.smtp_user = settings.smtp_user
        self.smtp_password = settings.smtp_password
        self.sendgrid_key = settings.sendgrid_api_key
    
    def send_email(
        self, 
        to_email: str, 
        subject: str, 
        body: str,
        is_follow_up: bool = False,
        lead_id: Optional[str] = None
    ) -> str:
        """
        Send an email to a lead
        """
        logger.info(f"Sending email to: {to_email}")
        
        # Check if human approval needed
        if settings.agent_mode == "human_in_loop":
            return self._request_approval(to_email, subject, body)
        
        # Send email
        try:
            if self.sendgrid_key:
                result = self._send_via_sendgrid(to_email, subject, body)
            else:
                result = self._send_via_smtp(to_email, subject, body)
            
            # Log to database
            if lead_id:
                self._log_email(lead_id, to_email, subject, body, is_follow_up)
            
            return f"✓ Email sent successfully to {to_email}\nSubject: {subject}"
            
        except Exception as e:
            logger.error(f"Error sending email: {e}")
            return f"✗ Failed to send email: {str(e)}"
    
    def _send_via_smtp(self, to_email: str, subject: str, body: str) -> bool:
        """
        Send email via SMTP
        """
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['From'] = self.from_email
            msg['To'] = to_email
            msg['Subject'] = subject
            
            # Add body
            html_body = body.replace('\n', '<br>')
            msg.attach(MIMEText(body, 'plain'))
            msg.attach(MIMEText(html_body, 'html'))
            
            # Connect and send
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                if self.smtp_user and self.smtp_password:
                    server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)
            
            return True
            
        except Exception as e:
            logger.error(f"SMTP send error: {e}")
            raise
    
    def _send_via_sendgrid(self, to_email: str, subject: str, body: str) -> bool:
        """
        Send email via SendGrid API
        """
        try:
            from sendgrid import SendGridAPIClient
            from sendgrid.helpers.mail import Mail
            
            message = Mail(
                from_email=self.from_email,
                to_emails=to_email,
                subject=subject,
                html_content=body.replace('\n', '<br>')
            )
            
            sg = SendGridAPIClient(self.sendgrid_key)
            response = sg.send(message)
            
            return response.status_code in [200, 201, 202]
            
        except Exception as e:
            logger.error(f"SendGrid send error: {e}")
            raise
    
    def _request_approval(self, to_email: str, subject: str, body: str) -> str:
        """
        Request human approval before sending
        """
        approval_message = f"""
[APPROVAL REQUIRED]

Email requires approval before sending:

To: {to_email}
Subject: {subject}

Body:
{body}

---
Awaiting human approval to send this email.
To approve, call: agent.approve_email(email_id)
"""
        logger.info("Email pending approval")
        return approval_message
    
    def _log_email(
        self, 
        lead_id: str, 
        to_email: str, 
        subject: str, 
        body: str,
        is_follow_up: bool
    ):
        """
        Log email to database
        """
        with db_manager.get_session() as session:
            # Get or create conversation
            conversation = session.query(ConversationDB).filter(
                ConversationDB.lead_id == lead_id,
                ConversationDB.status == "active"
            ).first()
            
            if not conversation:
                conversation = ConversationDB(
                    id=str(uuid.uuid4()),
                    lead_id=lead_id,
                    subject=subject,
                    channel=MessageChannel.EMAIL,
                    status="active",
                    created_at=datetime.utcnow()
                )
                session.add(conversation)
                session.flush()
            
            # Create message record
            message = MessageDB(
                id=str(uuid.uuid4()),
                conversation_id=conversation.id,
                role=MessageRole.AGENT,
                content=body,
                channel=MessageChannel.EMAIL,
                subject=subject,
                created_at=datetime.utcnow(),
                sent_at=datetime.utcnow()
            )
            
            session.add(message)
            
            # Update conversation
            conversation.message_count += 1
            conversation.last_message_at = datetime.utcnow()
            conversation.last_message_from = MessageRole.AGENT
            conversation.updated_at = datetime.utcnow()
            
            session.commit()
    
    def generate_cold_email(
        self, 
        lead_first_name: str,
        company_name: str,
        personalization_hook: str,
        value_proposition: str
    ) -> Dict[str, str]:
        """
        Generate a cold email using best practices
        """
        subject_lines = [
            f"{lead_first_name}, quick question about {company_name}",
            f"Idea for {company_name}'s growth",
            f"{company_name} + {settings.company_name}?",
        ]
        
        body = f"""Hi {lead_first_name},

{personalization_hook}

I'm {settings.agent_name} with {settings.company_name}. {value_proposition}

We've helped companies like {company_name} achieve [specific outcome]. For example, [brief case study or stat].

Would you be open to a brief conversation about [specific topic relevant to their pain point]?

Best,
{settings.agent_name}
{settings.company_name}
"""
        
        return {
            "subject": subject_lines[0],
            "subject_alternatives": subject_lines[1:],
            "body": body
        }
    
    def generate_follow_up(
        self,
        lead_first_name: str,
        previous_subject: str,
        new_angle: str,
        follow_up_number: int = 1
    ) -> Dict[str, str]:
        """
        Generate a follow-up email
        """
        if follow_up_number == 1:
            subject = f"Re: {previous_subject}"
            body = f"""Hi {lead_first_name},

Following up on my previous email. {new_angle}

Still interested in connecting for 15 minutes to discuss this?

Best,
{settings.agent_name}
"""
        elif follow_up_number == 2:
            subject = f"One more try - {new_angle[:40]}..."
            body = f"""Hi {lead_first_name},

{new_angle}

If this isn't a priority right now, no worries – just let me know and I won't follow up further.

Thanks,
{settings.agent_name}
"""
        else:
            # Breakup email
            subject = f"Closing the loop"
            body = f"""Hi {lead_first_name},

I haven't heard back, so I'm assuming this isn't the right time.

I'll close the loop on my end. If anything changes, feel free to reach out.

All the best,
{settings.agent_name}
"""
        
        return {
            "subject": subject,
            "body": body
        }

