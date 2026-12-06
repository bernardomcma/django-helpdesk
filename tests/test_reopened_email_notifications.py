from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase

from helpdesk.models import EmailTemplate, Queue, Ticket
from helpdesk.update_ticket import update_ticket

User = get_user_model()


class ReopenedTicketNotificationTests(TestCase):
    def setUp(self):
        self.queue = Queue.objects.create(title="Support", slug="support")
        self.staff = User.objects.create_user(
            username="staff_reopen", email="staff@example.com", is_staff=True
        )
        EmailTemplate.objects.get_or_create(
            template_name="reopened_submitter",
            locale=None,
            defaults={
                "subject": "(Reopened)",
                "heading": "Ticket Reopened",
                "plain_text": "Ticket {{ ticket.ticket }} reopened.",
                "html": "<p>Ticket {{ ticket.ticket }} reopened.</p>",
            },
        )
        self.ticket = Ticket.objects.create(
            title="Closed Ticket",
            queue=self.queue,
            submitter_email="client@example.com",
            status=Ticket.CLOSED_STATUS,
        )

    def test_reopen_without_comment_notifies_submitter_with_reopened_subject(self):
        mail.outbox.clear()
        update_ticket(
            self.staff,
            self.ticket,
            comment="",
            public=True,
            new_status=Ticket.REOPENED_STATUS,
        )
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("(Reopened)", mail.outbox[0].subject)
        self.assertIn("client@example.com", mail.outbox[0].to)
