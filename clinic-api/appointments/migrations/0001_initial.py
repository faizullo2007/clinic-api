import django.core.validators
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        ('doctors', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='Appointment',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('date', models.DateField(verbose_name='дата')),
                ('time', models.TimeField(verbose_name='время')),
                ('reason', models.TextField(verbose_name='причина посещения')),
                ('status', models.CharField(choices=[('scheduled', 'Запланирован'), ('completed', 'Состоялся'), ('no_show', 'Пациент не пришёл')], default='scheduled', max_length=20, verbose_name='статус')),
                ('rating', models.PositiveSmallIntegerField(blank=True, null=True, validators=[django.core.validators.MinValueValidator(1), django.core.validators.MaxValueValidator(5)], verbose_name='оценка')),
                ('review', models.TextField(blank=True, verbose_name='отзыв')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='создана')),
                ('doctor', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='appointments', to='doctors.doctor', verbose_name='врач')),
            ],
            options={
                'verbose_name': 'запись на приём',
                'verbose_name_plural': 'записи на приём',
                'ordering': ['-date', '-time'],
            },
        ),
    ]
