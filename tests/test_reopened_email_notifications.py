from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase

from helpdesk.email import send_info_email
from helpdesk.lib import safe_template_context
from helpdesk.models import EmailTemplate, FollowUp, Queue, Ticket
from helpdesk.update_ticket import update_ticket

User = get_user_model()


class ReopenedTicketNotificationTests(TestCase):
    def setUp(self):
        self.queue = Queue.objects.create(title="Support", slug="support")
        self.staff = User.objects.create_user(
            username="staff_reopen", email="staff@example.com", is_staff=True
        )
        self.ticket = Ticket.objects.create(
            title="Closed Ticket",
            queue=self.queue,
            submitter_email="client@example.com",
            status=Ticket.CLOSED_STATUS,
        )

    def test_migration_created_reopened_templates(self):
        for name in ("reopened_cc", "reopened_owner", "reopened_submitter"):
            self.assertTrue(
                EmailTemplate.objects.filter(template_name=name, locale=None).exists(),
                f"Expected template {name} from migration 0044.",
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

    def test_reopen_with_comment_includes_comment_in_submitter_email(self):
        mail.outbox.clear()
        update_ticket(
            self.staff,
            self.ticket,
            comment="Reopening after customer follow-up.",
            public=True,
            new_status=Ticket.REOPENED_STATUS,
        )
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("(Reopened)", mail.outbox[0].subject)
        self.assertIn("Reopening after customer follow-up.", mail.outbox[0].body)

    def test_send_info_email_uses_reopened_templates_on_email_reopen(self):
        mail.outbox.clear()
        self.ticket.status = Ticket.REOPENED_STATUS
        self.ticket.save()
        followup = FollowUp.objects.create(
            ticket=self.ticket,
            title="E-Mail Received",
            comment="Issue still happening",
            public=True,
            new_status=Ticket.REOPENED_STATUS,
        )
        context = safe_template_context(self.ticket)
        send_info_email("<msg-1@example.com>", followup, self.ticket, context, self.queue, new=False)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("(Reopened)", mail.outbox[0].subject)
        self.assertIn("Issue still happening", mail.outbox[0].body)

    def test_send_info_email_uses_updated_templates_when_already_reopened(self):
        mail.outbox.clear()
        self.ticket.status = Ticket.REOPENED_STATUS
        self.ticket.save()
        followup = FollowUp.objects.create(
            ticket=self.ticket,
            title="E-Mail Received",
            comment="Follow-up reply on already reopened ticket",
            public=True,
            new_status=None,
        )
        context = safe_template_context(self.ticket)
        send_info_email("<msg-2@example.com>", followup, self.ticket, context, self.queue, new=False)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("(Updated)", mail.outbox[0].subject)
