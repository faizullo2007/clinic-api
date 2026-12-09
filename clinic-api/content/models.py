from django.db import models


class PublishedModel(models.Model):
    title = models.CharField('заголовок', max_length=200)
    is_published = models.BooleanField('опубликовано', default=True)
    created_at = models.DateTimeField('создано', auto_now_add=True)

    class Meta:
        abstract = True
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class Announcement(PublishedModel):
    text = models.TextField('текст')
    is_important = models.BooleanField('важное', default=False)

    class Meta(PublishedModel.Meta):
        verbose_name = 'объявление'
        verbose_name_plural = 'доска объявлений'
        ordering = ['-is_important', '-created_at']


class Event(PublishedModel):
    description = models.TextField('описание')
    event_date = models.DateTimeField('дата и время')
    place = models.CharField('место', max_length=150, blank=True)
    image = models.ImageField('картинка', upload_to='events/', blank=True)

    class Meta(PublishedModel.Meta):
        verbose_name = 'событие'
        verbose_name_plural = 'события'
        ordering = ['event_date']


class Promotion(PublishedModel):
    description = models.TextField('описание')
    discount = models.PositiveSmallIntegerField('скидка, %', default=10)
    valid_until = models.DateField('действует до')
    image = models.ImageField('картинка', upload_to='promotions/', blank=True)

    class Meta(PublishedModel.Meta):
        verbose_name = 'акция'
        verbose_name_plural = 'акции'
        ordering = ['valid_until']


class AlbumPhoto(PublishedModel):
    image = models.ImageField('фото', upload_to='album/')
    description = models.CharField('подпись', max_length=255, blank=True)

    class Meta(PublishedModel.Meta):
        verbose_name = 'фото'
        verbose_name_plural = 'альбом клиники'
