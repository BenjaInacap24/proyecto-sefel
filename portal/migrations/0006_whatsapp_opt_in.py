from django.db import migrations, models
from django.db.models import F


def preserve_existing_whatsapp_channel_choice(apps, schema_editor):
    ServiceRequest = apps.get_model('portal', 'ServiceRequest')
    ClientProject = apps.get_model('portal', 'ClientProject')
    ServiceRequest.objects.filter(channel='phone').update(
        whatsapp_opt_in=True,
        whatsapp_opt_in_at=F('created_at'),
    )
    ClientProject.objects.filter(contact_channel='phone').update(
        whatsapp_opt_in=True,
        whatsapp_opt_in_at=F('created_at'),
    )


class Migration(migrations.Migration):
    dependencies = [('portal', '0005_notification_delivery')]

    operations = [
        migrations.AddField(
            model_name='servicerequest',
            name='whatsapp_opt_in',
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name='servicerequest',
            name='whatsapp_opt_in_at',
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='clientproject',
            name='whatsapp_opt_in',
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name='clientproject',
            name='whatsapp_opt_in_at',
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.RunPython(preserve_existing_whatsapp_channel_choice, migrations.RunPython.noop),
    ]
