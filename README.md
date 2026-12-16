# Matplotlib Inline Back-end for IPython and Jupyter

This package provides support for matplotlib to display figures directly inline in the Jupyter notebook and related clients, as shown below.

## Installation

With conda:

```bash
conda install -c conda-forge matplotlib-inline
```

With pip:

```bash
pip install matplotlib-inline
```

## Usage

Note that in current versions of JupyterLab and Jupyter Notebook, the explicit use of the `%matplotlib inline` directive is not needed anymore, though other third-party clients may still require it.

This will produce a figure immediately below:

```python
%matplotlib inline

import matplotlib.pyplot as plt
import numpy as np

x = np.linspace(0, 3*np.pi, 500)
plt.plot(x, np.sin(x**2))
plt.title('A simple chirp');
```

## Public API

The `matplotlib_inline.backend_inline` module exposes two helper functions for configuring inline figure rendering at runtime.

### `set_matplotlib_formats(*formats, **kwargs)`

Select the image formats generated for inline figures. Supported format names are `'png'`, `'retina'`, `'jpeg'`, `'svg'`, and `'pdf'` (the default is `{'png'}`). Any additional keyword arguments are merged with `InlineBackend.print_figure_kwargs` (which defaults to `{'bbox_inches': 'tight'}`) and passed to `figure.canvas.print_figure`.

```python
from matplotlib_inline.backend_inline import set_matplotlib_formats

set_matplotlib_formats("svg")
set_matplotlib_formats("png", "jpeg", pil_kwargs={"quality": 90})
```

You can also configure these options with the `%config` magic in a notebook:

```python
%config InlineBackend.figure_formats = {"png", "jpeg"}
%config InlineBackend.print_figure_kwargs = {"pil_kwargs": {"quality": 90}}
```

Or in `ipython_config.py`:

```python
c.InlineBackend.figure_formats = {"png", "jpeg"}
c.InlineBackend.print_figure_kwargs.update({"pil_kwargs": {"quality": 90}})
```

### `set_matplotlib_close(close=True)`

Control whether the inline backend automatically closes all matplotlib figures after each cell runs. By default `close` is `True` so plots from earlier cells do not leak into later cells. Set `close=False` when you want to refine an active figure across multiple cells.

```python
from matplotlib_inline.backend_inline import set_matplotlib_close

set_matplotlib_close(False)
```

The equivalent traitlets configuration option is `InlineBackend.close_figures`:

```python
%config InlineBackend.close_figures = False
```

Or in `ipython_config.py`:

```python
c.InlineBackend.close_figures = False
```

## License

Licensed under the terms of the BSD 3-Clause License, by the IPython Development Team (see `LICENSE` file).
