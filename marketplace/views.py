from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.views.decorators.http import require_POST

from .booking import create_booking, free_times
from .forms import BookingForm, ServiceForm, SignUpForm
from .models import Booking, Service


def home(request):
    services = Service.objects.filter(is_active=True).select_related("provider")
    q = request.GET.get("q", "").strip()
    city = request.GET.get("city", "").strip()
    category = request.GET.get("category", "")
    if q:
        services = services.filter(Q(title__icontains=q) | Q(description__icontains=q))
    if city:
        services = services.filter(city__icontains=city)
    if category:
        services = services.filter(category=category)
    counts = dict(Service.objects.filter(is_active=True).order_by().values_list("category").annotate(Count("pk")))
    chips = [(value, label, counts.get(value, 0)) for value, label in Service.Category.choices]
    params = request.GET.copy()
    params.pop("page", None)
    return render(request, "marketplace/home.html", {
        "page": Paginator(services, 9).get_page(request.GET.get("page")),
        "chips": chips, "total": sum(counts.values()),
        "q": q, "city": city, "category": category, "query": params.urlencode(),
    })


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.save())
        return redirect("dashboard")
    return render(request, "marketplace/form.html", {"form": form, "title": "Create your account"})


def service_detail(request, pk):
    service = get_object_or_404(Service.objects.select_related("provider"), pk=pk, is_active=True)
    form = BookingForm(request.POST or None)
    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect(f"/accounts/login/?next={request.path}")
        if request.user.is_provider:
            raise PermissionDenied("Use a customer account to book.")
        if form.is_valid():
            data = form.cleaned_data
            try:
                create_booking(service, request.user, data["date"], data["time"], data["address"], data["note"])
            except ValidationError as error:
                form.add_error("time", error)
            else:
                messages.success(request, "Request sent. The provider will confirm it.")
                return redirect("dashboard")
    return render(request, "marketplace/detail.html", {"service": service, "form": form})


def slots(request, pk):
    service = get_object_or_404(Service, pk=pk, is_active=True)
    try:
        day = parse_date(request.GET.get("date", ""))
    except ValueError:
        day = None
    if day is None:
        return JsonResponse({"error": "Invalid date"}, status=400)
    return JsonResponse({"times": [t.strftime("%H:%M") for t in free_times(service, day)]})


@login_required
def dashboard(request):
    if request.user.is_provider:
        bookings = Booking.objects.filter(service__provider=request.user)
    else:
        bookings = Booking.objects.filter(customer=request.user)
    return render(request, "marketplace/dashboard.html", {
        "bookings": bookings.select_related("service", "customer", "service__provider"),
        "services": request.user.services.all() if request.user.is_provider else None,
        "now": timezone.now(),
    })


@login_required
def service_edit(request, pk=None):
    if not request.user.is_provider:
        raise PermissionDenied
    service = get_object_or_404(Service, pk=pk, provider=request.user) if pk else Service(provider=request.user)
    form = ServiceForm(request.POST or None, instance=service)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Service saved.")
        return redirect("dashboard")
    return render(request, "marketplace/form.html", {"form": form, "title": "Edit service" if pk else "Add a service"})


@login_required
@require_POST
def booking_action(request, pk, action):
    booking = get_object_or_404(Booking.objects.select_related("service"), pk=pk)
    S = Booking.Status
    is_owner = booking.service.provider_id == request.user.pk
    is_customer = booking.customer_id == request.user.pk
    rules = {
        "accept": (is_owner, [S.PENDING], S.ACCEPTED),
        "decline": (is_owner, [S.PENDING], S.DECLINED),
        "complete": (is_owner and booking.end <= timezone.now(), [S.ACCEPTED], S.COMPLETED),
        "cancel": (is_customer and booking.start > timezone.now(), [S.PENDING, S.ACCEPTED], S.CANCELLED),
    }
    if action not in rules or not rules[action][0]:
        raise PermissionDenied
    _, allowed_from, new_status = rules[action]
    # Conditional update: a stale page cannot overwrite a newer status.
    if not Booking.objects.filter(pk=pk, status__in=allowed_from).update(status=new_status):
        messages.error(request, "That booking has already changed.")
    return redirect("dashboard")
