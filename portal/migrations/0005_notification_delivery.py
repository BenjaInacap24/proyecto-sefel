# Generated for email and WhatsApp delivery tracking.
import django.db.models.deletion
import portal.models
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('portal', '0004_admin_access')]

    operations = [
        migrations.AlterField(
            model_name='servicerequest',
            name='channel',
            field=models.CharField(choices=[('email', 'Correo'), ('phone', 'WhatsApp')], max_length=10),
        ),
        migrations.AlterField(
            model_name='clientproject',
            name='contact_channel',
            field=models.CharField(blank=True, choices=[('email', 'Correo'), ('phone', 'WhatsApp')], max_length=10),
        ),
        migrations.AlterField(
            model_name='notification',
            name='message',
            field=models.TextField(blank=True),
        ),
        migrations.AddField(
            model_name='notification',
            name='request',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='notifications', to='portal.servicerequest'),
        ),
        migrations.AddField(
            model_name='notification',
            name='project',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='notifications', to='portal.clientproject'),
        ),
        migrations.AddField(
            model_name='notification',
            name='event_id',
            field=models.CharField(db_index=True, default=portal.models.make_notification_id, max_length=36),
        ),
        migrations.AddField(
            model_name='notification',
            name='event',
            field=models.CharField(blank=True, max_length=80),
        ),
        migrations.AddField(
            model_name='notification',
            name='status',
            field=models.CharField(choices=[('demo', 'Demo local'), ('queued', 'En cola'), ('sent', 'Enviado'), ('failed', 'Fallido')], default='demo', max_length=12),
        ),
    ]
