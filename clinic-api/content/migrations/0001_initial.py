from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='AlbumPhoto',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=200, verbose_name='заголовок')),
                ('is_published', models.BooleanField(default=True, verbose_name='опубликовано')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='создано')),
                ('image', models.ImageField(upload_to='album/', verbose_name='фото')),
                ('description', models.CharField(blank=True, max_length=255, verbose_name='подпись')),
            ],
            options={
                'verbose_name': 'фото',
                'verbose_name_plural': 'альбом клиники',
                'ordering': ['-created_at'],
                'abstract': False,
            },
        ),
        migrations.CreateModel(
            name='Announcement',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=200, verbose_name='заголовок')),
                ('is_published', models.BooleanField(default=True, verbose_name='опубликовано')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='создано')),
                ('text', models.TextField(verbose_name='текст')),
                ('is_important', models.BooleanField(default=False, verbose_name='важное')),
            ],
            options={
                'verbose_name': 'объявление',
                'verbose_name_plural': 'доска объявлений',
                'ordering': ['-is_important', '-created_at'],
                'abstract': False,
            },
        ),
        migrations.CreateModel(
            name='Event',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=200, verbose_name='заголовок')),
                ('is_published', models.BooleanField(default=True, verbose_name='опубликовано')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='создано')),
                ('description', models.TextField(verbose_name='описание')),
                ('event_date', models.DateTimeField(verbose_name='дата и время')),
                ('place', models.CharField(blank=True, max_length=150, verbose_name='место')),
                ('image', models.ImageField(blank=True, upload_to='events/', verbose_name='картинка')),
            ],
            options={
                'verbose_name': 'событие',
                'verbose_name_plural': 'события',
                'ordering': ['event_date'],
                'abstract': False,
            },
        ),
        migrations.CreateModel(
            name='Promotion',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=200, verbose_name='заголовок')),
                ('is_published', models.BooleanField(default=True, verbose_name='опубликовано')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='создано')),
                ('description', models.TextField(verbose_name='описание')),
                ('discount', models.PositiveSmallIntegerField(default=10, verbose_name='скидка, %')),
                ('valid_until', models.DateField(verbose_name='действует до')),
                ('image', models.ImageField(blank=True, upload_to='promotions/', verbose_name='картинка')),
            ],
            options={
                'verbose_name': 'акция',
                'verbose_name_plural': 'акции',
                'ordering': ['valid_until'],
                'abstract': False,
            },
        ),
    ]
