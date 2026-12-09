import io
import random
from datetime import date, datetime, time, timedelta

from django.contrib.auth.models import Group, Permission
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.utils import timezone
from PIL import Image, ImageDraw, ImageFont

from appointments.models import Appointment
from clinic.permissions import CONTENT_GROUP, RECEPTION_GROUP
from content.models import AlbumPhoto, Announcement, Event, Promotion
from doctors.models import Doctor, Specialty
from users.models import User

PALETTE = ['#5b7083', '#6b8f71', '#8a7f72', '#6d6a8a', '#7a8b99', '#8c6e6e']

GROUP_PERMISSIONS = {
    RECEPTION_GROUP: {
        ('users', 'user'): ['view'],
        ('appointments', 'appointment'): ['view', 'change', 'delete'],
        ('doctors', 'doctor'): ['view'],
        ('doctors', 'specialty'): ['view'],
    },
    CONTENT_GROUP: {
        ('doctors', 'doctor'): ['view', 'add', 'change', 'delete'],
        ('doctors', 'specialty'): ['view', 'add', 'change', 'delete'],
        ('content', 'announcement'): ['view', 'add', 'change', 'delete'],
        ('content', 'event'): ['view', 'add', 'change', 'delete'],
        ('content', 'promotion'): ['view', 'add', 'change', 'delete'],
        ('content', 'albumphoto'): ['view', 'add', 'change', 'delete'],
    },
}

DOCTORS = [
    ('Терапевт', 'Каримова Нигора Рустамовна', 12, '101', '0,1,2,3,4'),
    ('Терапевт', 'Соколов Андрей Викторович', 7, '102', '0,2,4,5'),
    ('Кардиолог', 'Рахимов Фарход Саидович', 18, '205', '0,1,2,3,4'),
    ('Невролог', 'Белова Ольга Игоревна', 10, '207', '1,3,5'),
    ('Педиатр', 'Назарова Мадина Алиевна', 9, '110', '0,1,2,3,4'),
    ('Стоматолог', 'Юсупов Тимур Бахтиёрович', 14, '301', '0,1,2,3,4,5'),
]

SPECIALTIES = {
    'Терапевт': 'Первичный приём, диагностика и направление к узким специалистам.',
    'Кардиолог': 'Заболевания сердца и сосудов, ЭКГ, контроль давления.',
    'Невролог': 'Головные боли, нарушения сна, боли в спине.',
    'Педиатр': 'Здоровье детей от рождения до 18 лет.',
    'Стоматолог': 'Лечение и профилактика заболеваний зубов.',
}

REASONS = {
    'Терапевт': ['Плановый осмотр', 'Боль в горле и температура', 'Получить справку для работы'],
    'Кардиолог': ['Повышенное давление', 'Боли в области сердца', 'Расшифровка ЭКГ'],
    'Невролог': ['Головная боль по утрам', 'Боль в спине', 'Плохой сон'],
    'Педиатр': ['Профилактический осмотр ребёнка', 'Кашель у ребёнка', 'Справка в школу'],
    'Стоматолог': ['Чистка и осмотр зубов', 'Болит зуб', 'Кровоточат дёсны'],
}

REVIEWS = [
    (5, 'Очень внимательный врач, всё подробно объяснил.'),
    (5, 'Приняли вовремя, спасибо!'),
    (4, 'Хороший специалист, но пришлось немного подождать.'),
    (5, ''),
    (3, 'Нормально, но хотелось бы больше времени на приём.'),
]


def make_image(text, color, size=(800, 500)):
    img = Image.new('RGB', size, color)
    draw = ImageDraw.Draw(img)
    for y in range(size[1] // 2, size[1]):
        shade = int(40 * (y - size[1] / 2) / (size[1] / 2))
        draw.line([(0, y), (size[0], y)], fill=tuple(max(c - shade, 0) for c in img.getpixel((0, 0))))
    try:
        font = ImageFont.truetype('arial.ttf', size[1] // 12)
    except OSError:
        font = ImageFont.load_default()
    w = draw.textlength(text, font=font)
    draw.text(((size[0] - w) / 2, size[1] / 2 - size[1] // 24), text, fill='#f4f4f2', font=font)
    buffer = io.BytesIO()
    img.save(buffer, 'JPEG', quality=85)
    return ContentFile(buffer.getvalue())


def last_workday(doctor, days_ago):
    day = timezone.localdate() - timedelta(days=days_ago)
    while not doctor.works_on(day):
        day -= timedelta(days=1)
    return day


class Command(BaseCommand):
    help = 'Заполняет базу демонстрационными данными'

    def handle(self, *args, **options):
        random.seed(42)
        self.create_groups()
        users = self.create_users()
        doctors = self.create_doctors()
        self.create_appointments(users['patients'], doctors)
        self.create_content()
        self.stdout.write(self.style.SUCCESS('Готово! Демо-данные загружены.'))

    def create_groups(self):
        for group_name, rules in GROUP_PERMISSIONS.items():
            group, _ = Group.objects.get_or_create(name=group_name)
            perms = []
            for (app, model), actions in rules.items():
                codenames = [f'{a}_{model}' for a in actions]
                perms += Permission.objects.filter(content_type__app_label=app,
                                                   codename__in=codenames)
            group.permissions.set(perms)
        self.stdout.write('  группы администраторов созданы')

    def create_user(self, username, password, **fields):
        user, created = User.objects.get_or_create(username=username, defaults=fields)
        if created:
            user.set_password(password)
            user.save()
        return user

    def create_users(self):
        self.create_user('admin', 'Admin12345!', email='admin@clinic.tj', first_name='Главный',
                         last_name='Администратор', is_staff=True, is_superuser=True)
        reception = self.create_user('reception', 'Reception123!', email='reception@clinic.tj',
                                     first_name='Зарина', last_name='Регистратура', is_staff=True)
        reception.groups.add(Group.objects.get(name=RECEPTION_GROUP))
        content = self.create_user('content', 'Content123!', email='content@clinic.tj',
                                   first_name='Дилшод', last_name='Контентов', is_staff=True)
        content.groups.add(Group.objects.get(name=CONTENT_GROUP))

        patients = [
            self.create_user('patient', 'Patient123!', email='patient@mail.tj', first_name='Алишер',
                             last_name='Набиев', phone='+992 90 123 45 67', birth_date=date(1998, 4, 12)),
            self.create_user('malika', 'Patient123!', email='malika@mail.tj', first_name='Малика',
                             last_name='Шарипова', phone='+992 93 222 33 44', birth_date=date(1990, 9, 3)),
            self.create_user('ivan', 'Patient123!', email='ivan@mail.tj', first_name='Иван',
                             last_name='Петров', phone='+992 91 555 66 77', birth_date=date(1985, 1, 25)),
        ]
        self.stdout.write('  пользователи созданы')
        return {'patients': patients}

    def create_doctors(self):
        for name, description in SPECIALTIES.items():
            Specialty.objects.get_or_create(name=name, defaults={'description': description})

        doctors = []
        for i, (spec, full_name, exp, cabinet, days) in enumerate(DOCTORS):
            doctor, created = Doctor.objects.get_or_create(
                full_name=full_name,
                defaults={
                    'specialty': Specialty.objects.get(name=spec),
                    'experience_years': exp, 'cabinet': cabinet, 'work_days': days,
                    'bio': f'{spec}, стаж {exp} лет. Ведёт приём взрослых и детей, '
                           f'регулярно проходит курсы повышения квалификации.',
                    'work_start': time(9, 0), 'work_end': time(16, 0) if i % 2 else time(17, 0),
                },
            )
            if created:
                initials = ''.join(part[0] for part in full_name.split()[:2])
                doctor.photo.save(f'doctor_{doctor.pk}.jpg',
                                  make_image(initials, PALETTE[i % len(PALETTE)], (400, 400)))
            doctors.append(doctor)
        self.stdout.write('  врачи созданы')
        return doctors

    def create_appointments(self, patients, doctors):
        if Appointment.objects.exists():
            return
        for n in range(14):
            doctor = doctors[n % len(doctors)]
            rating, review = REVIEWS[n % len(REVIEWS)]
            Appointment.objects.get_or_create(
                doctor=doctor, date=last_workday(doctor, 3 + n * 2),
                time=doctor.all_slots()[n % 6],
                defaults={'patient': patients[n % len(patients)],
                          'reason': random.choice(REASONS[doctor.specialty.name]),
                          'status': Appointment.Status.COMPLETED,
                          'rating': rating if n % 4 else None, 'review': review if n % 4 else ''},
            )
        for n in range(4):
            doctor = doctors[n]
            day = timezone.localdate() + timedelta(days=2 + n)
            while not doctor.works_on(day):
                day += timedelta(days=1)
            Appointment.objects.get_or_create(
                doctor=doctor, date=day, time=doctor.all_slots()[2 + n],
                defaults={'patient': patients[n % len(patients)],
                          'reason': random.choice(REASONS[doctor.specialty.name])},
            )
        self.stdout.write('  записи на приём созданы')

    def create_content(self):
        if Announcement.objects.exists():
            return
        now = timezone.now()
        Announcement.objects.create(
            title='Режим работы в новогодние праздники', is_important=True,
            text='31 декабря клиника работает до 14:00, 1–2 января — выходные дни.')
        Announcement.objects.create(
            title='Запись через сайт',
            text='Теперь записаться к врачу можно онлайн в личном кабинете — без звонков и очередей.')
        Announcement.objects.create(
            title='Новый аппарат УЗИ',
            text='В кабинете 210 установлен новый аппарат ультразвуковой диагностики.')

        events = [
            ('День открытых дверей', 'Бесплатные консультации терапевта и измерение давления.', 5, 'Холл, 1 этаж'),
            ('Лекция «Здоровое сердце»', 'Кардиолог расскажет о профилактике гипертонии.', 12, 'Конференц-зал'),
            ('Неделя детского здоровья', 'Осмотры педиатра для детей до 7 лет без записи.', 20, 'Кабинет 110'),
        ]
        for i, (title, text, days, place) in enumerate(events):
            event = Event.objects.create(title=title, description=text, place=place,
                                         event_date=now + timedelta(days=days, hours=2))
            event.image.save(f'event_{event.pk}.jpg', make_image(title, PALETTE[i + 1]))

        promotions = [
            ('Чек-ап «Всё в порядке»', 'Комплексное обследование: анализы, ЭКГ, приём терапевта.', 20, 30),
            ('Профгигиена полости рта', 'Чистка зубов со скидкой при записи через сайт.', 15, 45),
            ('Семейный приём', 'Скидка на приём педиатра при записи двух и более детей.', 10, 60),
        ]
        for i, (title, text, discount, days) in enumerate(promotions):
            promo = Promotion.objects.create(title=title, description=text, discount=discount,
                                             valid_until=timezone.localdate() + timedelta(days=days))
            promo.image.save(f'promo_{promo.pk}.jpg', make_image(f'−{discount}%', PALETTE[i + 2]))

        photos = ['Холл клиники', 'Регистратура', 'Кабинет терапевта',
                  'Стоматология', 'Детский уголок', 'Лаборатория']
        for i, title in enumerate(photos):
            photo = AlbumPhoto(title=title, description=f'{title} — фото нашей клиники')
            photo.image.save(f'album_{i + 1}.jpg', make_image(title, PALETTE[i % len(PALETTE)]), save=False)
            photo.save()
        self.stdout.write('  контент сайта создан')
