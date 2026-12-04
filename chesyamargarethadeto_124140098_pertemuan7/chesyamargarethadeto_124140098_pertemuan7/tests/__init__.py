def includeme(config):
    """Initialize the model for a Pyramid app."""
    settings = config.get_settings()
    settings['tm.manager_hook'] = 'pyramid_tm.explicit_manager'

    config.include('pyramid_tm')
    config.include('pyramid_retry')

    # Gunakan dbengine yang disuntikkan oleh tests/conftest.py saat pytest berjalan
    engine = settings.get('dbengine') or get_engine(settings)
    session_factory = get_session_factory(engine)
    config.registry['dbsession_factory'] = session_factory


    def get_dbsession(request):
        # Saat test, conftest.py menyuntikkan sesi lewat environ 'app.dbsession'
        # agar request.dbsession memakai sesi yang SAMA dengan fixture dbsession.
        injected = request.environ.get('app.dbsession')
        if injected is not None:
            return injected
        return get_tm_session(session_factory, request.tm)

    config.add_request_method(get_dbsession, 'dbsession', reify=True)