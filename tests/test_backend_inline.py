import importlib.util
import sys
import types

import matplotlib
from matplotlib._pylab_helpers import Gcf


def _install_missing_stubs(monkeypatch):
    """Install minimal IPython/traitlets stubs only when absent from the environment."""
    if importlib.util.find_spec("traitlets") is None:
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
        monkeypatch.setitem(
            sys.modules, "traitlets.config.configurable", configurable_mod
        )

    if importlib.util.find_spec("IPython") is None:
        ipython_mod = types.ModuleType("IPython")
        ipython_mod.version_info = (8, 24, 0)
        ipython_mod.get_ipython = lambda: None
        core_mod = types.ModuleType("IPython.core")
        getipython_mod = types.ModuleType("IPython.core.getipython")
        getipython_mod.get_ipython = lambda: None
        shell_mod = types.ModuleType("IPython.core.interactiveshell")
        shell_mod.InteractiveShell = type("InteractiveShell", (), {})
        pylabtools_mod = types.ModuleType("IPython.core.pylabtools")
        pylabtools_mod.select_figure_formats = lambda *a, **kw: None
        display_mod = types.ModuleType("IPython.display")
        display_mod.display = lambda *a, **kw: None

        for name, mod in [
            ("IPython", ipython_mod),
            ("IPython.core", core_mod),
            ("IPython.core.getipython", getipython_mod),
            ("IPython.core.interactiveshell", shell_mod),
            ("IPython.core.pylabtools", pylabtools_mod),
            ("IPython.display", display_mod),
        ]:
            monkeypatch.setitem(sys.modules, name, mod)


def test_show_close_without_pyplot(monkeypatch):
    _install_missing_stubs(monkeypatch)
    monkeypatch.delitem(sys.modules, "matplotlib.pyplot", raising=False)
    monkeypatch.delitem(matplotlib.__dict__, "pyplot", raising=False)

    from matplotlib_inline import backend_inline

    displayed = []
    monkeypatch.setattr(
        backend_inline, "display", lambda fig, metadata=None: displayed.append(fig)
    )

    manager = backend_inline.new_figure_manager(1)
    Gcf._set_new_active_manager(manager)
    try:
        assert Gcf.get_all_fig_managers()
        backend_inline.show(close=True)
        assert len(displayed) == 1
        assert Gcf.get_all_fig_managers() == []
    finally:
        Gcf.destroy_all()
