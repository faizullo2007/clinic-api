from datetime import timedelta

from django.contrib.auth.models import Group
from django.utils import timezone
from rest_framework.test import APITestCase

from clinic.permissions import RECEPTION_GROUP
from doctors.models import Doctor, Specialty
from users.models import User

from .models import Appointment


class AppointmentTests(APITestCase):
    def setUp(self):
        spec = Specialty.objects.create(name='Терапевт')
        self.doctor = Doctor.objects.create(full_name='Тестов Тест', specialty=spec,
                                            work_days='0,1,2,3,4,5,6')
        self.patient = User.objects.create_user('p1', 'p1@test.tj', 'Pass12345!')
        self.other = User.objects.create_user('p2', 'p2@test.tj', 'Pass12345!')
        self.reception = User.objects.create_user('r1', 'r1@test.tj', 'Pass12345!', is_staff=True)
        self.reception.groups.add(Group.objects.create(name=RECEPTION_GROUP))
        self.tomorrow = (timezone.localdate() + timedelta(days=1)).isoformat()

    def login(self, username):
        res = self.client.post('/api/v1/auth/login/', {'username': username, 'password': 'Pass12345!'})
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {res.data['access']}")

    def book(self, time='10:00'):
        return self.client.post('/api/v1/appointments/', {
            'doctor': self.doctor.id, 'date': self.tomorrow, 'time': time,
            'reason': 'Плановый осмотр'})

    def test_register_and_login(self):
        res = self.client.post('/api/v1/auth/register/', {
            'username': 'new', 'email': 'new@test.tj', 'first_name': 'Новый',
            'last_name': 'Пациент', 'password': 'Strong123!', 'password2': 'Strong123!'})
        self.assertEqual(res.status_code, 201)
        res = self.client.post('/api/v1/auth/login/', {'username': 'new', 'password': 'Strong123!'})
        self.assertIn('access', res.data)
        self.assertEqual(res.data['user']['role'], 'patient')

    def test_anonymous_cannot_book(self):
        self.assertEqual(self.book().status_code, 401)

    def test_book_and_slot_is_taken(self):
        self.login('p1')
        self.assertEqual(self.book().status_code, 201)
        self.login('p2')
        res = self.book()
        self.assertEqual(res.status_code, 400)
        self.assertIn('time', res.data)

    def test_time_outside_schedule(self):
        self.login('p1')
        self.assertEqual(self.book('22:00').status_code, 400)

    def test_patient_sees_only_own(self):
        self.login('p1')
        self.book()
        self.login('p2')
        self.assertEqual(self.client.get('/api/v1/appointments/').data['count'], 0)

    def test_cancel_own_appointment(self):
        self.login('p1')
        pk = self.book().data['id']
        self.login('p2')
        self.assertEqual(self.client.delete(f'/api/v1/appointments/{pk}/').status_code, 404)
        self.login('p1')
        self.assertEqual(self.client.delete(f'/api/v1/appointments/{pk}/').status_code, 204)

    def test_rate_past_visit(self):
        past = Appointment.objects.create(patient=self.patient, doctor=self.doctor,
                                          date=timezone.localdate() - timedelta(days=2),
                                          time=self.doctor.all_slots()[0], reason='Осмотр')
        self.login('p1')
        res = self.client.post(f'/api/v1/appointments/{past.id}/rate/', {'rating': 5, 'review': 'Спасибо'})
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data['rating'], 5)
        res = self.client.post(f'/api/v1/appointments/{past.id}/rate/', {'rating': 1})
        self.assertEqual(res.status_code, 400)

    def test_patients_list_only_for_reception(self):
        self.login('p1')
        self.assertEqual(self.client.get('/api/v1/patients/').status_code, 403)
        self.login('r1')
        self.assertEqual(self.client.get('/api/v1/patients/').status_code, 200)

    def test_free_slots(self):
        self.login('p1')
        self.book('10:00')
        res = self.client.get(f'/api/v1/doctors/{self.doctor.id}/slots/?date={self.tomorrow}')
        self.assertNotIn('10:00', res.data['slots'])
        self.assertIn('10:30', res.data['slots'])
