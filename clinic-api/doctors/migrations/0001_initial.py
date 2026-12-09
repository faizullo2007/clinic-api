import datetime
import django.core.validators
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='Specialty',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=100, unique=True, verbose_name='название')),
                ('description', models.TextField(blank=True, verbose_name='описание')),
            ],
            options={
                'verbose_name': 'специальность',
                'verbose_name_plural': 'специальности',
                'ordering': ['name'],
            },
        ),
        migrations.CreateModel(
            name='Doctor',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('full_name', models.CharField(max_length=150, verbose_name='ФИО')),
                ('photo', models.ImageField(blank=True, upload_to='doctors/', verbose_name='фото')),
                ('bio', models.TextField(blank=True, verbose_name='о враче')),
                ('experience_years', models.PositiveSmallIntegerField(default=0, validators=[django.core.validators.MaxValueValidator(70)], verbose_name='стаж (лет)')),
                ('cabinet', models.CharField(blank=True, max_length=10, verbose_name='кабинет')),
                ('work_days', models.CharField(default='0,1,2,3,4', help_text='Номера дней через запятую, 0 — понедельник', max_length=20, verbose_name='рабочие дни')),
                ('work_start', models.TimeField(default=datetime.time(9, 0), verbose_name='начало приёма')),
                ('work_end', models.TimeField(default=datetime.time(17, 0), verbose_name='конец приёма')),
                ('slot_minutes', models.PositiveSmallIntegerField(default=30, validators=[django.core.validators.MinValueValidator(10), django.core.validators.MaxValueValidator(120)], verbose_name='длительность приёма (мин)')),
                ('is_active', models.BooleanField(default=True, verbose_name='принимает пациентов')),
                ('specialty', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='doctors', to='doctors.specialty', verbose_name='специальность')),
            ],
            options={
                'verbose_name': 'врач',
                'verbose_name_plural': 'врачи',
                'ordering': ['full_name'],
            },
        ),
    ]
