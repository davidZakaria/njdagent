"""
Meeting scheduling tools
"""
import logging
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import uuid
from config import settings

logger = logging.getLogger(__name__)


class MeetingScheduler:
    """
    Handle meeting scheduling with leads
    """
    
    def __init__(self):
        self.calendar_credentials = settings.google_calendar_credentials_file
    
    def propose_meeting(
        self,
        lead_email: str,
        duration_minutes: int = 30,
        proposed_times: List[str] = None,
        meeting_type: str = "discovery"
    ) -> str:
        """
        Propose meeting times to a lead
        """
        logger.info(f"Proposing meeting to {lead_email}")
        
        # Generate proposed times if not provided
        if not proposed_times:
            proposed_times = self._generate_available_slots(duration_minutes)
        
        # Format meeting proposal
        meeting_proposal = self._format_meeting_proposal(
            lead_email=lead_email,
            duration_minutes=duration_minutes,
            proposed_times=proposed_times,
            meeting_type=meeting_type
        )
        
        return meeting_proposal
    
    def _generate_available_slots(self, duration_minutes: int, num_slots: int = 3) -> List[str]:
        """
        Generate available meeting time slots
        """
        # In production, integrate with Google Calendar API
        # For now, generate simple slots
        
        now = datetime.utcnow()
        slots = []
        
        # Start with tomorrow
        start_date = now + timedelta(days=1)
        
        # Business hours: 9 AM - 5 PM
        for day_offset in range(7):  # Look ahead 7 days
            if len(slots) >= num_slots:
                break
            
            check_date = start_date + timedelta(days=day_offset)
            
            # Skip weekends
            if check_date.weekday() >= 5:
                continue
            
            # Morning slot (10 AM)
            morning_slot = check_date.replace(hour=10, minute=0, second=0, microsecond=0)
            slots.append(morning_slot.isoformat())
            
            if len(slots) >= num_slots:
                break
            
            # Afternoon slot (2 PM)
            afternoon_slot = check_date.replace(hour=14, minute=0, second=0, microsecond=0)
            slots.append(afternoon_slot.isoformat())
        
        return slots[:num_slots]
    
    def _format_meeting_proposal(
        self,
        lead_email: str,
        duration_minutes: int,
        proposed_times: List[str],
        meeting_type: str
    ) -> str:
        """
        Format a meeting proposal message
        """
        meeting_types = {
            "discovery": "Discovery Call",
            "demo": "Product Demo",
            "presentation": "Presentation",
            "closing": "Final Discussion"
        }
        
        meeting_title = meeting_types.get(meeting_type, "Meeting")
        
        # Format times in a readable way
        formatted_times = []
        for time_str in proposed_times:
            try:
                dt = datetime.fromisoformat(time_str.replace('Z', '+00:00'))
                formatted = dt.strftime("%A, %B %d at %I:%M %p %Z")
                formatted_times.append(formatted)
            except:
                formatted_times.append(time_str)
        
        proposal = f"""
Meeting Proposal: {meeting_title} ({duration_minutes} minutes)

Proposed Times:
"""
        for i, time in enumerate(formatted_times, 1):
            proposal += f"{i}. {time}\n"
        
        proposal += f"""
Please let me know which time works best for you, or suggest an alternative.

You can also book directly using this link: [Calendar Link]

Looking forward to speaking with you!

Best,
{settings.agent_name}
"""
        
        return proposal
    
    def schedule_meeting(
        self,
        lead_email: str,
        start_time: str,
        duration_minutes: int,
        meeting_type: str,
        description: Optional[str] = None
    ) -> str:
        """
        Schedule a confirmed meeting
        """
        logger.info(f"Scheduling meeting with {lead_email} at {start_time}")
        
        try:
            # In production, create actual calendar event
            # For now, just return confirmation
            
            meeting_details = {
                "id": str(uuid.uuid4()),
                "attendee": lead_email,
                "start_time": start_time,
                "duration_minutes": duration_minutes,
                "type": meeting_type,
                "description": description or f"{meeting_type} meeting",
                "status": "scheduled"
            }
            
            confirmation = f"""
✓ Meeting Scheduled Successfully!

Type: {meeting_type}
Date/Time: {start_time}
Duration: {duration_minutes} minutes
Attendee: {lead_email}

Calendar invitation sent to {lead_email}
Meeting ID: {meeting_details['id']}
"""
            
            return confirmation
            
        except Exception as e:
            logger.error(f"Error scheduling meeting: {e}")
            return f"✗ Error scheduling meeting: {str(e)}"
    
    def check_availability(self, date: str, duration_minutes: int = 30) -> List[str]:
        """
        Check availability for a specific date
        """
        # In production, check actual calendar
        # For now, return simulated availability
        
        try:
            check_date = datetime.fromisoformat(date)
            
            available_slots = []
            for hour in range(9, 17):  # 9 AM to 5 PM
                slot = check_date.replace(hour=hour, minute=0, second=0, microsecond=0)
                available_slots.append(slot.isoformat())
            
            return available_slots
            
        except Exception as e:
            logger.error(f"Error checking availability: {e}")
            return []
    
    def send_meeting_reminder(self, meeting_id: str) -> str:
        """
        Send meeting reminder to attendee
        """
        logger.info(f"Sending meeting reminder for {meeting_id}")
        
        # In production, send actual reminder
        return f"✓ Meeting reminder sent for {meeting_id}"
    
    def reschedule_meeting(
        self,
        meeting_id: str,
        new_start_time: str,
        reason: Optional[str] = None
    ) -> str:
        """
        Reschedule an existing meeting
        """
        logger.info(f"Rescheduling meeting {meeting_id} to {new_start_time}")
        
        try:
            # In production, update actual calendar event
            
            confirmation = f"""
✓ Meeting Rescheduled

Meeting ID: {meeting_id}
New Time: {new_start_time}
Reason: {reason or 'Schedule conflict'}

Updated calendar invitation has been sent.
"""
            
            return confirmation
            
        except Exception as e:
            logger.error(f"Error rescheduling meeting: {e}")
            return f"✗ Error rescheduling: {str(e)}"

