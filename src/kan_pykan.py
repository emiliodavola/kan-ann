import marimo

__generated_with = "0.13.6"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def _(mo):
    mo.md(
        r"""
    [Link directo youtube de Humai]([https://colab.research.google.com/drive/1zgKiPOLPu0vaW3p_xBxQWzIjLLkq6Ayf?usp=sharing](https://youtu.be/hNTE7y5Usqg?t=309))

    [Link notebook de Humai](https://colab.research.google.com/drive/1zgKiPOLPu0vaW3p_xBxQWzIjLLkq6Ayf?usp=sharing)
    """
    )
    return


@app.cell
def _():
    import torch
    import marimo as mo
    import matplotlib.pyplot as plt
    import os

    from kan import create_dataset, KAN
    return KAN, create_dataset, mo, os, plt, torch


@app.cell
def _(os):
    def borrar_archivos_en_carpeta(carpeta):
        if not os.path.isdir(carpeta):
            print(f"La ruta '{carpeta}' no es una carpeta válida.")
            return

        for nombre_archivo in os.listdir(carpeta):
            ruta_archivo = os.path.join(carpeta, nombre_archivo)
            if os.path.isfile(ruta_archivo):
                os.remove(ruta_archivo)
            elif os.path.isdir(ruta_archivo):
                # Opcional: si también quieres borrar carpetas dentro
                # import shutil
                # shutil.rmtree(ruta_archivo)
                pass

        print(f"Todos los archivos en '{carpeta}' han sido eliminados.")
    return (borrar_archivos_en_carpeta,)


@app.cell
def _(create_dataset, torch):
    f = lambda x: torch.sin(x[:, [0]] ** 2 + x[:, [1]] ** 2)

    data = create_dataset(f, n_var=2)

    print(f"{data['train_input'].shape}, {data['train_label'].shape}")
    return (data,)


@app.cell
def _(KAN):
    model = KAN(width=[2, 1, 1], grid=20, k=3, seed=42)
    return (model,)


@app.cell
def _(data, model, plt):
    model(data["train_input"])
    model.plot()
    plt.show()
    return


@app.cell
def _(data, model):
    model.fit(data, steps=200)
    return


@app.cell
def _(model, plt):
    model.plot()
    plt.show()
    return


@app.cell
def _(borrar_archivos_en_carpeta):
    borrar_archivos_en_carpeta("./figures/")
    borrar_archivos_en_carpeta("./model/")
    return


if __name__ == "__main__":
    app.run()
