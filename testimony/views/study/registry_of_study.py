from django.shortcuts import (
    render,
    redirect
)

from django.contrib import messages

from testimony.models import (
    Study,
    Conversation,
    Publication
)


def registry_of_study(request):

    if request.method == 'POST':

        conversation = Conversation.objects.get(
            id=request.POST.get(
                'conversation_id'
            )
        )

        publication = Publication.objects.get(
            id=request.POST.get(
                'publication_id'
            )
        )

        study = Study(
            conversation=conversation,
            publication=publication,
            where_to_continue=request.POST.get(
                'continuation_point'
            )
        )

        study.save()

        messages.success(
            request,
            'Estudo cadastrado com sucesso!',
            extra_tags='study'
        )

        return redirect(
            'registry_of_study'
        )

    conversations = (
        Conversation.objects.all()
    )

    publications = (
        Publication.objects.all()
    )

    return render(
        request,
        'testimony/study/registry/registry_of_study.html',
        {
            'conversations': conversations,
            'publications': publications
        }
    )