from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from marketplace.models import Service, User

PASSWORD = "demo-pass-123"


class Command(BaseCommand):
    help = "Create sample accounts and services."

    def add_arguments(self, parser):
        parser.add_argument("--force", action="store_true", help="Allow when DEBUG is off")

    def handle(self, *args, **options):
        if not (settings.DEBUG or options["force"]):
            raise CommandError("Demo accounts have a public password. Use --force for a demo site only.")
        users = {}
        for name, is_provider in [("demo_customer", False), ("demo_provider", True)]:
            user, created = User.objects.get_or_create(username=name, defaults={"is_provider": is_provider})
            if created:
                user.set_password(PASSWORD)
                user.save()
            users[name] = user
        samples = [
            ("Home deep cleaning", "cleaning", "Zaria", 15000, 180),
            ("Leaking pipe repair", "plumbing", "Kaduna", 8000, 60),
            ("Wiring and socket fixes", "electrical", "Zaria", 7000, 60),
            ("Hair braiding", "beauty", "Abuja", 12000, 240),
            ("Maths home tutoring", "tutoring", "Zaria", 5000, 90),
            ("Phone screen replacement", "repairs", "Kano", 10000, 60),
        ]
        for title, category, city, price, minutes in samples:
            Service.objects.get_or_create(
                provider=users["demo_provider"], title=title,
                defaults={"category": category, "city": city, "price": price, "duration_minutes": minutes,
                          "description": f"Sample listing: {title.lower()} in {city}."})
        self.stdout.write(f"Done. Log in as demo_customer or demo_provider with {PASSWORD}")
