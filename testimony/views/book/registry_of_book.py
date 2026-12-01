from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages

from testimony.models import Publication, Magazine, Leaflet, Book, Video


def registry_of_book(request):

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
        chapter_quantity = request.POST.get('chapter_quantity')

        # Retrieve existing publication
        publication = get_object_or_404(
            publications,
            id=publication_id
        )

        # Retrieve inherited publication data
        description = publication.description
        year = publication.year

        # Create Book using the existing parent record
        book = Book(
            publication_ptr=publication,
            description=description,
            year=year,
            chapter_quantity=int(chapter_quantity)
        )

        book.save()

        messages.success(
            request,
            "Livro cadastrado com sucesso!",
            extra_tags="book"
        )

        return redirect('registry_of_book')

    return render(
        request,
        'testimony/book/registry/registry_of_book.html',
        {
            'publications': publications
        }
    )