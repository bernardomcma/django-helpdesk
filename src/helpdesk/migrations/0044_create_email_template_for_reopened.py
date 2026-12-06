from django.db import migrations

REOPENED_TEMPLATES = [
    {
        "template_name": "reopened_cc",
        "subject": "(Reopened)",
        "heading": "Ticket Reopened",
        "plain_text": (
            'Hi,\r\n\r\nTicket {{ ticket.ticket }} ("{{ ticket.title }}") '
            'submitted by {{ ticket.submitter_email|default:"Unknown" }} '
            "has been reopened.\r\n\r\nView online: {{ ticket.staff_url }}\r\n\r\n"
            "{{ comment }}"
        ),
        "html": (
            '<p style="font-family: sans-serif; font-size: 1em;">Hi,</p>'
            '<p style="font-family: sans-serif; font-size: 1em;">'
            "Ticket <b>{{ ticket.ticket }}</b> (<i>{{ ticket.title }}</i>) "
            'submitted by {{ ticket.submitter_email|default:"Unknown" }} '
            "has been reopened.</p>"
            '<p style="font-family: sans-serif; font-size: 1em;">'
            '<a href="{{ ticket.staff_url }}">View online</a></p>'
            '<blockquote style="font-family: sans-serif; font-size: 1em;">'
            "{{ comment }}</blockquote>"
        ),
    },
    {
        "template_name": "reopened_owner",
        "subject": "(Reopened)",
        "heading": "Ticket Reopened",
        "plain_text": (
            'Hi,\r\n\r\nTicket {{ ticket.ticket }} ("{{ ticket.title }}") '
            "assigned to you has been reopened.\r\n\r\n"
            "View online: {{ ticket.staff_url }}\r\n\r\n{{ comment }}"
        ),
        "html": (
            '<p style="font-family: sans-serif; font-size: 1em;">Hi,</p>'
            '<p style="font-family: sans-serif; font-size: 1em;">'
            "Ticket <b>{{ ticket.ticket }}</b> (<i>{{ ticket.title }}</i>) "
            "assigned to you has been reopened.</p>"
            '<p style="font-family: sans-serif; font-size: 1em;">'
            '<a href="{{ ticket.staff_url }}">View online</a></p>'
            '<blockquote style="font-family: sans-serif; font-size: 1em;">'
            "{{ comment }}</blockquote>"
        ),
    },
    {
        "template_name": "reopened_submitter",
        "subject": "(Reopened)",
        "heading": "Ticket Reopened",
        "plain_text": (
            'Hi,\r\n\r\nYour ticket "{{ ticket.title }}" ({{ ticket.ticket }}) '
            "has been reopened.\r\n\r\n"
            "{% if comment %}{{ comment }}\r\n\r\n{% endif %}"
            "You can view this ticket online at {{ ticket.ticket_url|safe }}"
        ),
        "html": (
            '<p style="font-family: sans-serif; font-size: 1em;">Hi,</p>'
            '<p style="font-family: sans-serif; font-size: 1em;">'
            "Your ticket <i>{{ ticket.title }}</i> (<b>{{ ticket.ticket }}</b>) "
            "has been reopened.</p>"
            "{% if comment %}"
            '<blockquote style="font-family: sans-serif; font-size: 1em;">'
            "{{ comment }}</blockquote>"
            "{% endif %}"
            '<p style="font-family: sans-serif; font-size: 1em;">'
            'You can view this ticket online at <a href="{{ ticket.ticket_url|safe }}">'
            "{{ ticket.ticket_url|safe }}</a>.</p>"
        ),
    },
]


def forwards_func(apps, schema_editor):
    EmailTemplate = apps.get_model("helpdesk", "EmailTemplate")
    db_alias = schema_editor.connection.alias
    for tpl in REOPENED_TEMPLATES:
        EmailTemplate.objects.using(db_alias).get_or_create(
            template_name=tpl["template_name"],
            locale=None,
            defaults={
                "subject": tpl["subject"],
                "heading": tpl["heading"],
                "plain_text": tpl["plain_text"],
                "html": tpl["html"],
            },
        )


def reverse_func(apps, schema_editor):
    EmailTemplate = apps.get_model("helpdesk", "EmailTemplate")
    db_alias = schema_editor.connection.alias
    EmailTemplate.objects.using(db_alias).filter(
        template_name__in=[tpl["template_name"] for tpl in REOPENED_TEMPLATES],
        locale=None,
    ).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("helpdesk", "0043_fix_on_delete_behaviour"),
    ]

    operations = [
        migrations.RunPython(forwards_func, reverse_func),
    ]
