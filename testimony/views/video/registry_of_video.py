from datetime import timedelta

from django.shortcuts import (
    render,
    redirect,
    get_object_or_404
)

from django.contrib import messages

from testimony.models import (
    Publication,
    Video,
    Magazine,
    Book,
    Leaflet
)


def registry_of_video(request):

    publications = Publication.objects.exclude(
        id__in=Magazine.objects.values_list('id', flat=True)
    ).exclude(
        id__in=Book.objects.values_list('id', flat=True)
    ).exclude(
        id__in=Leaflet.objects.values_list('id', flat=True)
    ).exclude(
        id__in=Video.objects.values_list('id', flat=True)
    )

    if request.method == 'POST':

        publication_id = request.POST.get('publication_id')
        duration_value = request.POST.get('duration')

        # Retrieve existing publication
        publication = get_object_or_404(
            Publication,
            id=publication_id
        )

        # Convert duration to timedelta
        hours, minutes, seconds = map(
            int,
            duration_value.split(':')
        )

        duration = timedelta(
            hours=hours,
            minutes=minutes,
            seconds=seconds
        )

        # Retrieve inherited attributes
        description = publication.description
        year = publication.year

        # Create video
        video = Video(
            publication_ptr=publication,
            description=description,
            year=year,
            duration=duration
        )

        video.save()

        messages.success(
            request,
            'Vídeo cadastrado com sucesso!',
            extra_tags='video'
        )

        return redirect(
            'registry_of_video'
        )

    return render(
        request,
        'testimony/video/registry/registry_of_video.html',
        {
            'publications': publications
        }
    )