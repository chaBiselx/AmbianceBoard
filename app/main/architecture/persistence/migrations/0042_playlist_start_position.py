from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('main', '0041_generalnotification_message_en')]

    operations = [
        migrations.AddField(
            model_name='playlist', name='start_position_mode',
            field=models.CharField(choices=[('DISABLED', 'Disabled'), ('PERCENT', 'Percentage'), ('TIME', 'Time (seconds)')], default='DISABLED', max_length=8),
        ),
        migrations.AddField(model_name='playlist', name='start_position_min', field=models.PositiveIntegerField(default=0)),
        migrations.AddField(model_name='playlist', name='start_position_max', field=models.PositiveIntegerField(default=0)),
    ]