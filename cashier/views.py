from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.utils import timezone
from django.db.models import Count, Sum
from films.models import Screening, Hall, Seat
from bookings.models import Booking, Ticket
from django.contrib.admin.views.decorators import staff_member_required


@staff_member_required
def cashier_dashboard(request):
    today = timezone.now().date()

    today_screenings = Screening.objects.filter(
        start_time__date=today
    ).select_related('film', 'hall').order_by('start_time')

    from django.db.models import Count, Sum

    today_stats = Ticket.objects.filter(
        booking__created_at__date=today,
        booking__status__in=['reserved', 'paid', 'used']
    ).aggregate(
        total_tickets=Count('id'),
        total_revenue=Sum('price')
    )

    booking_count = Booking.objects.filter(
        created_at__date=today,
        status__in=['reserved', 'paid', 'used']
    ).count()

    context = {
        'today_screenings': today_screenings,
        'today_stats': {
            'total_bookings': booking_count,
            'total_tickets': today_stats['total_tickets'] or 0,
            'total_revenue': today_stats['total_revenue'] or 0,
        },
        'today': today,
    }
    return render(request, 'cashier/dashboard.html', context)


@staff_member_required
def cashier_booking(request, screening_id):
    screening = get_object_or_404(
        Screening.objects.select_related('film', 'hall'),
        pk=screening_id
    )

    seats = Seat.objects.filter(hall=screening.hall).order_by('row', 'number')

    booked_tickets = Ticket.objects.filter(
        booking__screening=screening,
        booking__status__in=['reserved', 'paid', 'used']
    ).select_related('seat', 'booking')

    booked_seat_ids = [ticket.seat_id for ticket in booked_tickets]

    total_seats = screening.hall.seats.count()
    booked_seats_count = len(booked_seat_ids)
    free_seats = total_seats - booked_seats_count

    seats_by_row = {}
    for seat in seats:
        if seat.row not in seats_by_row:
            seats_by_row[seat.row] = []

        ticket_info = None
        for ticket in booked_tickets:
            if ticket.seat_id == seat.id:
                ticket_info = {
                    'booking_id': ticket.booking.id,
                    'customer_name': ticket.booking.customer_name,
                    'status': ticket.booking.get_status_display()
                }
                break

        seats_by_row[seat.row].append({
            'id': seat.id,
            'number': seat.number,
            'is_booked': seat.id in booked_seat_ids,
            'ticket_info': ticket_info
        })

    if request.method == 'POST':
        action = request.POST.get('action')
        selected_seat_ids = request.POST.getlist('seats')

        if action == 'book' and selected_seat_ids:
            request.session['cashier_selected_seats'] = selected_seat_ids
            request.session['cashier_screening_id'] = screening_id
            return redirect('cashier:create_booking', screening_id=screening_id)

        elif action == 'cancel_booking':
            booking_id = request.POST.get('booking_id')
            try:
                booking = Booking.objects.get(id=booking_id)
                booking.status = 'cancelled'
                booking.save()
                messages.success(request, f'Бронь #{booking_id} отменена.')
            except Booking.DoesNotExist:
                messages.error(request, 'Бронь не найдена.')

            return redirect('cashier:screening_booking', screening_id=screening_id)

    context = {
        'screening': screening,
        'seats_by_row': seats_by_row,
        'booked_seat_ids': booked_seat_ids,
        'free_seats': free_seats,
        'booked_seats_count': booked_seats_count,
    }

    return render(request, 'cashier/screening_booking.html', context)


@staff_member_required
def create_booking(request, screening_id):
    screening = get_object_or_404(Screening, pk=screening_id)

    selected_seat_ids = request.session.get('cashier_selected_seats', [])
    if not selected_seat_ids:
        messages.error(request, 'Не выбраны места для бронирования.')
        return redirect('cashier:screening_booking', screening_id=screening_id)

    seats = Seat.objects.filter(id__in=selected_seat_ids).order_by('row', 'number')
    total_price = len(seats) * screening.price

    if request.method == 'POST':
        try:
            customer_name = request.POST.get('customer_name', '').strip()
            customer_phone = request.POST.get('customer_phone', '').strip()

            if not customer_name:
                messages.error(request, 'Введите имя клиента.')
                return redirect('cashier:create_booking', screening_id=screening_id)

            booked_tickets = Ticket.objects.filter(
                booking__screening=screening,
                booking__status__in=['reserved', 'paid', 'used'],
                seat_id__in=selected_seat_ids
            )
            if booked_tickets.exists():
                messages.error(request, 'Некоторые места уже заняты.')
                return redirect('cashier:screening_booking', screening_id=screening_id)

            booking = Booking.objects.create(
                customer_name=customer_name,
                customer_email=request.POST.get('customer_email', '').strip(),
                customer_phone=customer_phone,
                screening=screening,
                status='paid',
                total_cost=total_price
            )

            for seat in seats:
                Ticket.objects.create(
                    booking=booking,
                    seat=seat,
                    price=screening.price
                )

            request.session.pop('cashier_selected_seats', None)
            request.session.pop('cashier_screening_id', None)

            messages.success(request, f'Билеты успешно проданы! Номер брони: #{booking.id}')
            return redirect('cashier:screening_booking', screening_id=screening_id)

        except Exception as e:
            messages.error(request, f'Ошибка при создании брони: {str(e)}')

    context = {
        'screening': screening,
        'seats': seats,
        'total_price': total_price,
        'ticket_count': len(seats),
    }

    return render(request, 'cashier/create_booking.html', context)