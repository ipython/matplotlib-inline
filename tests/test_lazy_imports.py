import importlib
import importlib.util
import sys
import types


def _install_traitlets_stub_if_missing(monkeypatch):
    if importlib.util.find_spec("traitlets") is not None:
        return

    traitlets_mod = types.ModuleType("traitlets")

    class _Trait:
        def __init__(self, default=None, **kwargs):
            self.default = default

        def tag(self, **kwargs):
            return self

        def __set_name__(self, owner, name):
            self.name = name

        def __get__(self, obj, objtype=None):
            if obj is None:
                return self
            return obj.__dict__.get(self.name, self.default)

        def __set__(self, obj, value):
            obj.__dict__[self.name] = value

    class _Configurable:
        _instance = None

        @classmethod
        def instance(cls, **kwargs):
            if cls._instance is None:
                cls._instance = cls()
            return cls._instance

    traitlets_mod.Bool = _Trait
    traitlets_mod.Dict = _Trait
    traitlets_mod.Instance = _Trait
    traitlets_mod.Set = _Trait
    traitlets_mod.TraitError = Exception
    traitlets_mod.Unicode = _Trait

    config_mod = types.ModuleType("traitlets.config")
    configurable_mod = types.ModuleType("traitlets.config.configurable")
    configurable_mod.SingletonConfigurable = _Configurable

    monkeypatch.setitem(sys.modules, "traitlets", traitlets_mod)
    monkeypatch.setitem(sys.modules, "traitlets.config", config_mod)
    monkeypatch.setitem(sys.modules, "traitlets.config.configurable", configurable_mod)


def test_import_without_matplotlib_or_ipython(monkeypatch):
    _install_traitlets_stub_if_missing(monkeypatch)

    for name in list(sys.modules):
        if name == "matplotlib_inline" or name.startswith("matplotlib_inline."):
            monkeypatch.delitem(sys.modules, name, raising=False)
        elif name in ("matplotlib", "IPython") or name.startswith(
            ("matplotlib.", "IPython.")
        ):
            monkeypatch.setitem(sys.modules, name, None)

    monkeypatch.setitem(sys.modules, "matplotlib", None)
    monkeypatch.setitem(sys.modules, "IPython", None)

    pkg = importlib.import_module("matplotlib_inline")
    assert hasattr(pkg, "config")
    assert hasattr(pkg, "backend_inline")


def test_lazy_figure_canvas_and_manager(monkeypatch):
    _install_traitlets_stub_if_missing(monkeypatch)
    if importlib.util.find_spec("IPython") is None:
        ipython_mod = types.ModuleType("IPython")
        ipython_mod.version_info = (8, 24, 0)
        display_mod = types.ModuleType("IPython.display")
        display_mod.display = lambda *a, **kw: None
        monkeypatch.setitem(sys.modules, "IPython", ipython_mod)
        monkeypatch.setitem(sys.modules, "IPython.display", display_mod)

    from matplotlib.backends.backend_agg import FigureCanvasAgg

    from matplotlib_inline import backend_inline

    assert backend_inline.FigureCanvas is FigureCanvasAgg
    assert "FigureCanvas" in vars(backend_inline)
    manager = backend_inline.new_figure_manager(1)
    assert isinstance(manager.canvas, FigureCanvasAgg)
