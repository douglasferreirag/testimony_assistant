from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages

from testimony.models import Publication, Leaflet, Magazine, Book, Video


def registry_of_leaflet(request):

    publications = Publication.objects.exclude(
        id__in=Magazine.objects.values_list('id', flat=True)
    ).exclude(
        id__in=Leaflet.objects.values_list('id', flat=True)
    ).exclude(
        id__in=Book.objects.values_list('id', flat=True)
    ).exclude(
        id__in=Video.objects.values_list('id', flat=True)
    )

    if request.method == 'POST':

        publication_id = request.POST.get('publication_id')
        size = request.POST.get('size')

        # Retrieve existing publication
        publication = get_object_or_404(
            publications,
            id=publication_id
        )

        # Retrieve inherited publication data
        description = publication.description
        year = publication.year

        # Create Leaflet using the existing parent record
        leaflet = Leaflet(
            publication_ptr=publication,
            description=description,
            year=year,
            size=size
        )

        leaflet.save()

        messages.success(
            request,
            'Folheto cadastrado com sucesso!',
            extra_tags='leaflet'
        )

        return redirect('registry_of_leaflet')

    return render(
        request,
        'testimony/leaflet/registry/registry_of_leaflet.html',
        {
            'publications': publications
        }
    )