
class Container:
    """Very lightweight service container. Expand with bindings, singletons, contextuals."""
    def __init__(self):
        self._bindings = {}
        self._singletons = {}
        self.db = None  # Database instance

    def bind(self, key, factory, singleton=False):
        self._bindings[key] = (factory, singleton)

    def singleton(self, key, factory):
        self.bind(key, factory, singleton=True)

    def make(self, key):
        if key in self._singletons:
            return self._singletons[key]
        factory, singleton = self._bindings.get(key, (None, False))
        if factory is None:
            raise KeyError(f"No binding for {key}")
        instance = factory(self)
        if singleton:
            self._singletons[key] = instance
        return instance
