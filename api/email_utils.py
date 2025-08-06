"""
Email utility functions for the fitness studio application
"""
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.utils.html import strip_tags

def send_booking_email(booking, email_type):
    """
    Send booking-related emails based on email type
    
    Args:
        booking: Booking instance
        email_type: 'confirmation', 'cancellation', or 'completion'
    
    Returns:
        bool: True if email sent successfully, False otherwise
    """
    try:
        # Email templates based on type
        email_templates = {
            'confirmation': {
                'subject': f'Booking Confirmation - {booking.workout.name}',
                'message': f"""
Dear {booking.client_name},

Your booking has been confirmed!

Workout Details:
- Class: {booking.workout.name}
- Instructor: {booking.workout.instructor}
- Date & Time: {booking.workout.time.strftime('%A, %B %d, %Y at %I:%M %p')}
- Duration: {booking.workout.duration} minutes
- Number of spots: {booking.count}
- Booking ID: {booking.id}

Location: Fitness Studio

Please arrive 10 minutes before the class starts.
Bring comfortable workout clothes and a water bottle.

If you need to cancel your booking, please contact us or use our cancellation system.

Thank you for choosing our fitness studio!

Best regards,
Fitness Studio Team
                """
            },
            'cancellation': {
                'subject': f'Booking Cancelled - {booking.workout.name}',
                'message': f"""
Dear {booking.client_name},

Your booking has been cancelled.

Cancelled Booking Details:
- Class: {booking.workout.name}
- Instructor: {booking.workout.instructor}
- Date & Time: {booking.workout.time.strftime('%A, %B %d, %Y at %I:%M %p')}
- Number of spots: {booking.count}
- Booking ID: {booking.id}

Your spot has been released and is now available for other members.

If you cancelled this booking yourself, no further action is needed.
If this cancellation was unexpected, please contact us immediately.

You can book another class anytime through our booking system.

Thank you for your understanding.

Best regards,
Fitness Studio Team
                """
            },
            'completion': {
                'subject': f'Class Completed - {booking.workout.name}',
                'message': f"""
Dear {booking.client_name},

Thank you for attending your fitness class!

Completed Class Details:
- Class: {booking.workout.name}
- Instructor: {booking.workout.instructor}
- Date & Time: {booking.workout.time.strftime('%A, %B %d, %Y at %I:%M %p')}
- Number of spots: {booking.count}
- Booking ID: {booking.id}

We hope you enjoyed your workout session!

Don't forget to book your next class to continue your fitness journey.
Rate your experience and help us improve our services.

Keep up the great work!

Best regards,
Fitness Studio Team
                """
            }
        }
        
        # Get email template
        if email_type not in email_templates:
            print(f"❌ Invalid email type: {email_type}")
            return False
        
        template = email_templates[email_type]
        
        # Email settings
        from_email = settings.DEFAULT_FROM_EMAIL
        recipient_list = [booking.client_email]
        
        # Send email
        send_mail(
            subject=template['subject'],
            message=template['message'],
            from_email=from_email,
            recipient_list=recipient_list,
            fail_silently=False,
        )
        
        print(f"✅ {email_type.capitalize()} email sent to {booking.client_email} for booking {booking.id}")
        return True
        
    except Exception as e:
        print(f"❌ Failed to send {email_type} email: {str(e)}")
        return False


def send_custom_email(subject, message, recipient_email, from_email=None):
    """
    Send a custom email
    
    Args:
        subject: Email subject
        message: Email message content
        recipient_email: Recipient email address
        from_email: Sender email (optional, uses default if not provided)
    
    Returns:
        bool: True if email sent successfully, False otherwise
    """
    try:
        if not from_email:
            from_email = settings.DEFAULT_FROM_EMAIL
        
        send_mail(
            subject=subject,
            message=message,
            from_email=from_email,
            recipient_list=[recipient_email],
            fail_silently=False,
        )
        
        print(f"✅ Custom email sent to {recipient_email}")
        return True
        
    except Exception as e:
        print(f"❌ Failed to send custom email: {str(e)}")
        return False


def send_bulk_email(subject, message, recipient_emails, from_email=None):
    """
    Send bulk emails to multiple recipients
    
    Args:
        subject: Email subject
        message: Email message content
        recipient_emails: List of recipient email addresses
        from_email: Sender email (optional, uses default if not provided)
    
    Returns:
        dict: Results with success/failure counts
    """
    try:
        if not from_email:
            from_email = settings.DEFAULT_FROM_EMAIL
        
        success_count = 0
        failure_count = 0
        
        for email in recipient_emails:
            try:
                send_mail(
                    subject=subject,
                    message=message,
                    from_email=from_email,
                    recipient_list=[email],
                    fail_silently=False,
                )
                success_count += 1
                print(f"✅ Email sent to {email}")
                
            except Exception as e:
                failure_count += 1
                print(f"❌ Failed to send email to {email}: {str(e)}")
        
        print(f"📊 Bulk email results: {success_count} sent, {failure_count} failed")
        return {
            'success_count': success_count,
            'failure_count': failure_count,
            'total_recipients': len(recipient_emails)
        }
        
    except Exception as e:
        print(f"❌ Failed to send bulk emails: {str(e)}")
        return {
            'success_count': 0,
            'failure_count': len(recipient_emails),
            'total_recipients': len(recipient_emails)
        }
