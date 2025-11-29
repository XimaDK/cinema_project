from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.utils import timezone
from films.models import Screening, Seat
from .models import Booking, Ticket


def booking_view(request, screening_id):
    screening = get_object_or_404(
        Screening.objects.select_related('film', 'hall'),
        pk=screening_id
    )

    if screening.start_time <= timezone.now():
        messages.error(request, 'Этот сеанс уже начался или завершился.')
        return redirect('films:schedule')

    seats = Seat.objects.filter(hall=screening.hall).order_by('row', 'number')

    booked_tickets = Ticket.objects.filter(
        booking__screening=screening,
        booking__status__in=['reserved', 'paid', 'used']
    ).select_related('seat')

    booked_seat_ids = [ticket.seat_id for ticket in booked_tickets]

    seats_by_row = {}
    for seat in seats:
        if seat.row not in seats_by_row:
            seats_by_row[seat.row] = []
        seats_by_row[seat.row].append({
            'id': seat.id,
            'number': seat.number,
            'is_booked': seat.id in booked_seat_ids
        })

    if request.method == 'POST':
        selected_seat_ids = request.POST.getlist('seats')
        if not selected_seat_ids:
            messages.error(request, 'Пожалуйста, выберите хотя бы одно место.')
            return redirect('bookings:booking', screening_id=screening_id)

        for seat_id in selected_seat_ids:
            if int(seat_id) in booked_seat_ids:
                messages.error(request, 'Одно из выбранных мест уже занято. Пожалуйста, обновите страницу.')
                return redirect('bookings:booking', screening_id=screening_id)

        request.session['selected_seats'] = selected_seat_ids
        request.session['screening_id'] = screening_id

        return redirect('bookings:checkout', screening_id=screening_id)

    context = {
        'screening': screening,
        'seats_by_row': seats_by_row,
        'booked_seat_ids': booked_seat_ids,
        'ticket_price': float(screening.price),
    }

    return render(request, 'bookings/booking.html', context)


def checkout_view(request, screening_id):
    screening = get_object_or_404(Screening, pk=screening_id)

    selected_seat_ids = request.session.get('selected_seats', [])
    if not selected_seat_ids:
        messages.error(request, 'Сессия истекла. Пожалуйста, выберите места заново.')
        return redirect('bookings:booking', screening_id=screening_id)

    seats = Seat.objects.filter(id__in=selected_seat_ids).order_by('row', 'number')
    total_price = len(seats) * screening.price

    if request.method == 'POST':
        try:
            customer_name = request.POST.get('customer_name', '').strip()
            customer_email = request.POST.get('customer_email', '').strip()

            if not customer_name:
                raise ValidationError('Пожалуйста, введите ваше имя.')
            if not customer_email:
                raise ValidationError('Пожалуйста, введите ваш email.')

            booked_tickets = Ticket.objects.filter(
                booking__screening=screening,
                booking__status__in=['reserved', 'paid', 'used'],
                seat_id__in=selected_seat_ids
            )
            if booked_tickets.exists():
                raise ValidationError('Некоторые выбранные места уже заняты. Пожалуйста, выберите другие места.')

            booking = Booking.objects.create(
                customer_name=customer_name,
                customer_email=customer_email,
                customer_phone=request.POST.get('customer_phone', '').strip(),
                screening=screening,
                status='reserved',
                total_cost=total_price
            )

            for seat in seats:
                Ticket.objects.create(
                    booking=booking,
                    seat=seat,
                    price=screening.price
                )

            request.session.pop('selected_seats', None)
            request.session.pop('screening_id', None)

            messages.success(request, f'Бронь #{booking.id} успешно создана! На ваш email отправлено подтверждение.')
            return redirect('bookings:booking_success', booking_id=booking.id)

        except ValidationError as e:
            messages.error(request, str(e))
        except Exception as e:
            messages.error(request, 'Произошла ошибка при оформлении заказа. Попробуйте еще раз.')

    context = {
        'screening': screening,
        'seats': seats,
        'total_price': total_price,
        'ticket_count': len(seats),
    }

    return render(request, 'bookings/checkout.html', context)


def booking_success(request, booking_id):
    booking = get_object_or_404(
        Booking.objects.select_related('screening__film', 'screening__hall'),
        pk=booking_id
    )

    tickets = booking.tickets.select_related('seat').all()

    context = {
        'booking': booking,
        'tickets': tickets
    }

    return render(request, 'bookings/booking_success.html', context)