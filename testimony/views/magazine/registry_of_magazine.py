from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages

from testimony.models import Publication, Magazine, Leaflet, Book, Video


def registry_of_magazine(request):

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
        magazine_type = request.POST.get('type')

        # Retrieve existing publication
        publication = get_object_or_404(
            publications,
            id=publication_id
        )

        # Retrieve inherited publication data
        description = publication.description
        year = publication.year

        # Create Magazine using the existing parent record
        magazine = Magazine(
            publication_ptr=publication,
            description=description,
            year=year,
            type=magazine_type
        )

        magazine.save()

        messages.success(
            request,
            'Revista cadastrada com sucesso!',
            extra_tags='magazine'
        )

        return redirect('registry_of_magazine')

    return render(
        request,
        'testimony/magazine/registry/registry_of_magazine.html',
        {
            'publications': publications
        }
    )