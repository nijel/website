# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='BannedIP',
            fields=[
                ('id', models.AutoField(verbose_name='ID', serialize=False, auto_created=True, primary_key=True)),
                ('ip_address', models.IPAddressField()),
            ],
            options={
                'ordering': ('ip_address',),
                'verbose_name': 'Banned IP',
                'verbose_name_plural': 'Banned IPs',
            },
        ),
        migrations.CreateModel(
            name='Blacklist',
            fields=[
                ('id', models.AutoField(verbose_name='ID', serialize=False, auto_created=True, primary_key=True)),
                ('name', models.CharField(help_text="The name of the blacklist, e.g. 'drugs' or 'porn'.", max_length=100)),
                ('weight', models.FloatField(default=1.0, help_text='Any score from this blacklist will be multiplied by this value; the default of 1 means the score will be used as is.')),
            ],
            options={
                'ordering': ('name', '-weight'),
            },
        ),
        migrations.CreateModel(
            name='Phrase',
            fields=[
                ('id', models.AutoField(verbose_name='ID', serialize=False, auto_created=True, primary_key=True)),
                ('phrase', models.CharField(max_length=100)),
                ('blacklist', models.ForeignKey(related_name='phrases', to='fccv.Blacklist')),
            ],
            options={
                'ordering': ('blacklist', 'phrase'),
            },
        ),
        migrations.AlterUniqueTogether(
            name='phrase',
            unique_together=set([('blacklist', 'phrase')]),
        ),
    ]
