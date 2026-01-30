# Generated manually for OrganizationMembership.role_title

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0008_accountverificationtoken'),
    ]

    operations = [
        migrations.AddField(
            model_name='organizationmembership',
            name='role_title',
            field=models.CharField(blank=True, help_text='Display title in organization (e.g. MD, CTO, CEO). Optional.', max_length=100),
        ),
    ]
