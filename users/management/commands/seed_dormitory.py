import random
from django.core.management.base import BaseCommand
from django.contrib.auth.hashers import make_password
from users.models import User
from rooms.models import Room
from students.models import Student
from registrations.models import Registration
from payments.models import Payment
from django.utils import timezone
from datetime import timedelta

class Command(BaseCommand):
    help = 'Seeds the database with initial dormitory data'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding data...')

        # 1. Create Admins
        admin, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@example.com',
                'password': make_password('admin123'),
                'role': 'admin',
                'is_staff': True,
                'is_superuser': True
            }
        )
        if created:
            self.stdout.write('Created admin user.')

        # 2. Create Rooms
        buildings = ['A', 'B', 'C']
        rooms = []
        for b in buildings:
            for i in range(1, 11):
                room_number = f'{b}{i:02d}'
                room, created = Room.objects.get_or_create(
                    room_number=room_number,
                    defaults={
                        'building': f'Building {b}',
                        'capacity': 4,
                        'price': random.choice([1500000, 2000000, 2500000]),
                        'status': 'available'
                    }
                )
                rooms.append(room)
        
        self.stdout.write(f'Generated {len(rooms)} rooms.')

        # 3. Create Students (PRO Version)
        first_names = ['Nguyễn', 'Trần', 'Lê', 'Phạm', 'Hoàng', 'Huỳnh', 'Phan', 'Vũ', 'Võ', 'Đặng', 'Bùi', 'Đỗ', 'Hồ', 'Ngô', 'Dương', 'Lý']
        middle_names = ['Văn', 'Thị', 'Minh', 'Anh', 'Đức', 'Thanh', 'Hữu', 'Quốc', 'Ngọc', 'Nhật', 'Trọng', 'Kim', 'Bảo', 'Tường', 'Hải']
        last_names = ['An', 'Bình', 'Chi', 'Dương', 'Em', 'Giang', 'Hùng', 'Hương', 'Khanh', 'Linh', 'Minh', 'Nam', 'Oanh', 'Phúc', 'Quang', 'Sơn', 'Tuấn', 'Vinh', 'Xuân', 'Yên']
        
        addresses = ['Hà Nội', 'TP. Hồ Chí Minh', 'Đà Nẵng', 'Cần Thơ', 'Hải Phòng', 'Huế', 'Nha Trang', 'Đà Lạt', 'Biên Hòa', 'Vũng Tàu']
        
        students = []
        for i in range(1, 101):
            f = random.choice(first_names)
            m = random.choice(middle_names)
            l = random.choice(last_names)
            full_name = f"{f} {m} {l}"
            
            gender = 'female' if m == 'Thị' or m == 'Ngọc' or m == 'Kim' else 'male'
            if random.random() > 0.8: gender = random.choice(['male', 'female', 'other'])
            
            username = f'student_{i:03d}'
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'email': f'{username}@dormitory.com',
                    'password': make_password('student123'),
                    'role': 'user'
                }
            )
            
            student, _ = Student.objects.get_or_create(
                user=user,
                defaults={
                    'student_code': f'SV2024{i:04d}',
                    'name': full_name,
                    'gender': gender,
                    'phone': f'09{random.randint(10000000, 99999999)}',
                    'address': random.choice(addresses),
                    'birth_date': timezone.now().date() - timedelta(days=random.randint(18*365, 22*365))
                }
            )
            students.append(student)

        self.stdout.write(f'Generated {len(students)} students.')

        # 4. Create Registrations (Realistic Distribution)
        random.shuffle(students)
        approved_students = students[:80]
        pending_students = students[80:95]
        
        for student in approved_students:
            room = random.choice([r for r in rooms if r.registrations.count() < r.capacity])
            if room:
                Registration.objects.get_or_create(
                    student=student,
                    room=room,
                    defaults={
                        'status': 'approved',
                        'registration_date': timezone.now() - timedelta(days=random.randint(1, 60))
                    }
                )
                if room.registrations.count() >= room.capacity:
                    room.status = 'full'
                    room.save()

        for student in pending_students:
            room = random.choice(rooms)
            Registration.objects.get_or_create(
                student=student,
                room=room,
                defaults={
                    'status': 'pending',
                    'registration_date': timezone.now() - timedelta(days=random.randint(1, 5))
                }
            )

        self.stdout.write('Generated realistic registrations.')

        # 5. Create Payments (Comprehensive list)
        for student in approved_students:
            num_payments = random.randint(1, 3)
            for j in range(num_payments):
                Payment.objects.create(
                    student=student,
                    amount=random.choice([1500000, 2000000, 2500000]),
                    payment_method=random.choice(['bank', 'online', 'cash']),
                    status=random.choice(['paid', 'paid', 'paid', 'pending']), # mostly paid
                    payment_date=timezone.now() - timedelta(days=random.randint(1, 90))
                )

        self.stdout.write(self.style.SUCCESS('Successfully seeded database with PRO data!'))
