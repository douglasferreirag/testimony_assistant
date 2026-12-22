
from django.shortcuts import render, redirect
from django.contrib import messages
from django.utils import timezone

from testimony.models import Publication


def registry_of_publication(request):

    if request.method == 'POST':

        publication = Publication(
            id=request.POST.get('id'),
            description=request.POST.get('description'),
            year=timezone.localdate().year
        )

        try:

            # Check for duplicate publication
            if Publication.objects.filter(id=publication.id).exists():

                messages.warning(
                    request,
                    'Esta publicação já está cadastrada.',
                    extra_tags='publication'
                )

                return redirect('registry_of_publication')

            # Save publication
            publication.save()

            messages.success(
                request,
                'Publicação cadastrada com sucesso!',
                extra_tags='publication'
            )

        except Exception:

            messages.error(
                request,
                'Não foi possível cadastrar a publicação.',
                extra_tags='publication'
            )

        return redirect('registry_of_publication')

    return render(
        request,
        'testimony/publication/registry/registry_of_publication.html',
        {
            'current_year': timezone.localdate().year
        }
    )
