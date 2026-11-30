from django.shortcuts import render, redirect
from django.contrib import messages

from testimony.models import Leaflet


def registry_of_leaflet(request):

    if request.method == 'POST':

        leaflet_id = request.POST.get('id').strip()

        if Leaflet.objects.filter(id=leaflet_id).exists():

            messages.warning(
                request,
                'This leaflet is already registered!',
                extra_tags='leaflet'
            )

            return redirect('registry_of_leaflet')

        leaflet = Leaflet(
            id=leaflet_id,
            description=request.POST.get(
                'description'
            ).strip(),
            year=int(
                request.POST.get('year')
            ),
            size=request.POST.get('size')
        )

        leaflet.save()

        messages.success(
            request,
            'Leaflet successfully registered!',
            extra_tags='leaflet'
        )

        return redirect('registry_of_leaflet')

    return render(
        request,
        'testimony/leaflet/registry/registry_of_leaflet.html'
    )
