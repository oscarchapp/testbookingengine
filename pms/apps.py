from django.apps import AppConfig


class PmsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'pms'

    def ready(self):
        # Monkeypatch django.template.context.Context.__copy__ to avoid
        # AttributeError when tests capture rendered template contexts.
        try:
            from django.template import context as template_context

            def _safe_context_copy(self):
                """Safer implementation of Context.__copy__.
                Create a shallow duplicate without calling __init__ to
                avoid constructor requirements (e.g., RequestContext).
                """
                dup = object.__new__(type(self))

                # copy dicts if present
                if hasattr(self, 'dicts'):
                    try:
                        dup.dicts = self.dicts[:]
                    except Exception:
                        dup.dicts = list(self.dicts)
                else:
                    dup.dicts = []

                # copy common attributes if present
                if hasattr(self, 'autoescape'):
                    dup.autoescape = self.autoescape
                if hasattr(self, 'render_context'):
                    dup.render_context = self.render_context
                return dup

            # Apply the monkeypatch
            template_context.Context.__copy__ = _safe_context_copy
        except Exception:
            # If anything goes wrong during startup, don't break app load.
            pass
