
from django.shortcuts import (
    render,
    redirect,
    get_object_or_404
)

from django.contrib import messages
from django.utils import timezone

from testimony.models import (
    Delivery,
    Letter,
    Territory
)


def registry_of_letter_delivery(request):

    if request.method == 'POST':

        letter = get_object_or_404(
            Letter,
            id=request.POST.get('letter_id')
        )

        territory = get_object_or_404(
            Territory,
            id=request.POST.get('territory_id')
        )

        delivery = Delivery(
            letter=letter,
            territory=territory,
            delivery_date=timezone.localdate(),
            location=request.POST.get('location')
        )

        delivery.save()

        messages.success(
            request,
            'Entrega de carta cadastrada com sucesso!',
            extra_tags='letter_delivery'
        )

        return redirect('registry_of_letter_delivery')

    letters = Letter.objects.all()

    territories = Territory.objects.all()

    return render(
        request,
        'testimony/letter_delivery/registry/registry_of_letter_delivery.html',
        {
            'letters': letters,
            'territories': territories,
            'current_date': timezone.localdate()
        }
    )
