from pyramid.view import notfound_view_config


@notfound_view_config(renderer='chesyamargarethadeto_124140098_pertemuan7:templates/404.jinja2')
def notfound_view(request):
    request.response.status = 404
    return {}
