from datetime import datetime, time, timedelta

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Specialty(models.Model):
    name = models.CharField('название', max_length=100, unique=True)
    description = models.TextField('описание', blank=True)

    class Meta:
        verbose_name = 'специальность'
        verbose_name_plural = 'специальности'
        ordering = ['name']

    def __str__(self):
        return self.name


class Doctor(models.Model):
    full_name = models.CharField('ФИО', max_length=150)
    specialty = models.ForeignKey(Specialty, on_delete=models.PROTECT,
                                  related_name='doctors', verbose_name='специальность')
    photo = models.ImageField('фото', upload_to='doctors/', blank=True)
    bio = models.TextField('о враче', blank=True)
    experience_years = models.PositiveSmallIntegerField(
        'стаж (лет)', default=0, validators=[MaxValueValidator(70)])
    cabinet = models.CharField('кабинет', max_length=10, blank=True)

    work_days = models.CharField('рабочие дни', max_length=20, default='0,1,2,3,4',
                                 help_text='Номера дней через запятую, 0 — понедельник')
    work_start = models.TimeField('начало приёма', default=time(9, 0))
    work_end = models.TimeField('конец приёма', default=time(17, 0))
    slot_minutes = models.PositiveSmallIntegerField(
        'длительность приёма (мин)', default=30,
        validators=[MinValueValidator(10), MaxValueValidator(120)])

    is_active = models.BooleanField('принимает пациентов', default=True)

    class Meta:
        verbose_name = 'врач'
        verbose_name_plural = 'врачи'
        ordering = ['full_name']

    def __str__(self):
        return f'{self.full_name} ({self.specialty})'

    def get_work_days(self):
        return [int(d) for d in self.work_days.split(',') if d.strip().isdigit()]

    def works_on(self, day):
        return day.weekday() in self.get_work_days()

    def all_slots(self):
        slots = []
        current = datetime.combine(datetime.today(), self.work_start)
        end = datetime.combine(datetime.today(), self.work_end)
        step = timedelta(minutes=self.slot_minutes)
        while current + step <= end:
            slots.append(current.time())
            current += step
        return slots
