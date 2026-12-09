from datetime import datetime

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone

from doctors.models import Doctor


class Appointment(models.Model):
    class Status(models.TextChoices):
        SCHEDULED = 'scheduled', 'Запланирован'
        COMPLETED = 'completed', 'Состоялся'
        NO_SHOW = 'no_show', 'Пациент не пришёл'

    patient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                related_name='appointments', verbose_name='пациент')
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE,
                               related_name='appointments', verbose_name='врач')
    date = models.DateField('дата')
    time = models.TimeField('время')
    reason = models.TextField('причина посещения')
    status = models.CharField('статус', max_length=20, choices=Status.choices,
                              default=Status.SCHEDULED)

    rating = models.PositiveSmallIntegerField(
        'оценка', null=True, blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(5)])
    review = models.TextField('отзыв', blank=True)

    created_at = models.DateTimeField('создана', auto_now_add=True)

    class Meta:
        verbose_name = 'запись на приём'
        verbose_name_plural = 'записи на приём'
        ordering = ['-date', '-time']
        constraints = [
            models.UniqueConstraint(fields=['doctor', 'date', 'time'], name='unique_doctor_slot'),
        ]

    def __str__(self):
        return f'{self.patient} → {self.doctor.full_name}, {self.date} {self.time:%H:%M}'

    @property
    def starts_at(self):
        return timezone.make_aware(datetime.combine(self.date, self.time))

    @property
    def is_past(self):
        return self.starts_at <= timezone.now()

    @property
    def can_cancel(self):
        return not self.is_past

    @property
    def can_rate(self):
        return self.is_past and self.status != self.Status.NO_SHOW and self.rating is None
