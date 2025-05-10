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
    # Librerías
    import numpy as np
    import torch
    import torch.nn as nn
    import torch.nn.functional as F
    import marimo as mo
    import matplotlib.pyplot as plt

    from torch.nn.parameter import Parameter
    from scipy.interpolate import BSpline
    from sklearn.datasets import make_regression
    from sklearn.model_selection import train_test_split
    from sklearn.preprocessing import MinMaxScaler
    return (
        BSpline,
        F,
        MinMaxScaler,
        Parameter,
        make_regression,
        mo,
        nn,
        plt,
        torch,
        train_test_split,
    )


@app.cell
def _(torch):
    # ¿Tenemos GPU disponible?
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"CUDA: {torch.cuda.is_available()}")
    return (device,)


@app.cell
def _(BSpline, F, Parameter, nn, torch):
    # Creamos la función de activación univariada
    class UnivariateActivationFunction(nn.Module):
        def __init__(self, degree=3, control_pts=10):
            super(UnivariateActivationFunction, self).__init__()

            self.degree = degree
            self.control_pts = control_pts

            # Initialize control points for B-spline with small random values
            self.control_points = Parameter(torch.randn(control_pts) * 0.01)
            self.knots = torch.linspace(0, 1, control_pts + degree + 1)

            # Initialize a single weight parameter with a small random value
            self.w = Parameter(torch.randn(1) * 0.01)

        def forward(self, x):
            # Compute SiLU (Sigmoid Linear Unit) activation
            silu_x = F.silu(x)

            # Compute B-spline basis functions
            spline_x = self.compute_bspline(x)

            # Combine SiLU and B-spline
            phi_x = self.w * (silu_x + spline_x)

            return phi_x

        def compute_bspline(self, x):
            # Store the original device of the input tensor
            original_device = x.device

            # Ensure knots and control points are on the same device as x
            knots = self.knots.to("cpu")
            control_points = self.control_points.to("cpu").detach()

            # Store original shape
            original_shape = x.shape

            # Flatten the tensor and move to CPU
            x_flat = x.reshape(-1).to("cpu")

            # Compute B-spline basis functions for each element
            bspline_values = []
            for i in range(x_flat.size(0)):
                # Explicitly convert the output to float to ensure it's a simple scalar
                bspline_value = float(
                    BSpline(
                        knots.numpy(),  # Convert to numpy array
                        control_points.numpy(),  # Convert to numpy array
                        self.degree,
                    )(x_flat[i].item())
                )
                bspline_values.append(bspline_value)

            # Convert back to a tensor with the same shape as the input AND on the same device
            bspline_values = (
                torch.tensor(bspline_values, dtype=torch.float32)
                .reshape(original_shape)
                .to(original_device)
            )

            return bspline_values
    return (UnivariateActivationFunction,)


@app.cell
def _(UnivariateActivationFunction, nn, torch):
    # Creamos la capa que va a contener a las funciones, polinomios de tercer grado en este ejemplo, a entrenar
    class KANLayer(nn.Module):
        def __init__(self, in_features, out_features, degree=3, control_pts=10):
            super(KANLayer, self).__init__()
            self.in_features = in_features
            self.out_features = out_features
            self.degree = degree
            self.control_pts = control_pts

            # Initialize the matrix of univariate functions
            self.phi_matrix = nn.ModuleList()

            for i in range(in_features):
                row = nn.ModuleList()

                for j in range(out_features):
                    row.append(UnivariateActivationFunction(degree, control_pts))

                self.phi_matrix.append(row)

        def forward(self, x):
            # Compute the output using the univariate functions
            out = torch.zeros(x.size(0), self.out_features, device=x.device)
            for i in range(self.in_features):
                for j in range(self.out_features):
                    out[:, j] += self.phi_matrix[i][j](x[:, i])
            return out
    return (KANLayer,)


@app.cell
def _(KANLayer, nn):
    # Creamos la clase de la red neuronal completa
    class KANModel(nn.Module):
        def __init__(self, input_size, hidden_size, output_size):
            super(KANModel, self).__init__()
            self.hidden = KANLayer(input_size, hidden_size)
            self.output = KANLayer(hidden_size, output_size)

        def forward(self, x):
            x = self.hidden(x)
            x = self.output(x)
            return x
    return (KANModel,)


@app.cell
def _(make_regression, train_test_split):
    # Creamos datos sintéticos
    X, y = make_regression(n_samples=1_000, n_features=2, noise=0.1)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)
    return X_test, X_train, y_test, y_train


@app.cell
def _(X_test, X_train, plt, y_test, y_train):
    # Graficamos los datos para ver su distribución conjunta
    plt.figure(figsize=(10, 6))
    plt.scatter(
        X_train[:, 0],
        X_train[:, 1],
        c=y_train,
        cmap="viridis",
        label="Entrenamiento",
    )
    plt.scatter(
        X_test[:, 0],
        X_test[:, 1],
        c=y_test,
        cmap="viridis",
        marker="x",
        s=50,
        label="Prueba",
    )
    plt.colorbar(label="Valor objetivo (y)")
    plt.xlabel("Característica 1")
    plt.ylabel("Característica 2")
    plt.xlim(-4, 4)
    plt.ylim(-4, 4)
    plt.title("Dataset de Regresión (Entrenamiento y Prueba)")
    plt.legend()
    plt.grid(True)
    plt.show()
    return


@app.cell
def _(MinMaxScaler, torch):
    # Creamos una función para scalar y convertir en tensor
    def scale_and_convert_to_tensor(X_train, X_test, y_train, y_test, device="cpu"):
        # Definimos los Scalers
        scaler_x = MinMaxScaler()
        scaler_y = MinMaxScaler()

        # Fiteamos los Scalers y transformamos la data
        X_train = scaler_x.fit_transform(X_train)
        X_test = scaler_x.transform(X_test)
        y_train = scaler_y.fit_transform(y_train.reshape(-1, 1)).flatten()
        y_test = scaler_y.transform(y_test.reshape(-1, 1)).flatten()

        # Lo convertimos a tensores de Pytorch
        X_train = torch.tensor(X_train, dtype=torch.float32).to(device)
        X_test = torch.tensor(X_test, dtype=torch.float32).to(device)
        y_train = torch.tensor(y_train, dtype=torch.float32).to(device)
        y_test = torch.tensor(y_test, dtype=torch.float32).to(device)

        return X_train, X_test, y_train, y_test
    return (scale_and_convert_to_tensor,)


@app.cell
def _(X_test, X_train, device, scale_and_convert_to_tensor, y_test, y_train):
    X_train_tensor, X_test_tensor, y_train_tensor, y_test_tensor = (
        scale_and_convert_to_tensor(X_train, X_test, y_train, y_test, device)
    )
    return X_test_tensor, X_train_tensor, y_test_tensor, y_train_tensor


@app.cell
def _(KANModel, device, nn, torch):
    # Definimos el modelo, la función de perdida y el optimizador
    model = KANModel(input_size=2, hidden_size=5, output_size=1).to(device)
    criterion = nn.MSELoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=0.1)
    return criterion, model, optimizer


@app.cell
def _(X_train_tensor, criterion, model, optimizer, y_train_tensor):
    # Entrenamos la red neuronal
    num_epochs = 110
    for epoch in range(num_epochs):
        model.train()
        optimizer.zero_grad()
        outputs = model(X_train_tensor).squeeze()
        loss = criterion(outputs, y_train_tensor)
        loss.backward()
        optimizer.step()

        if (epoch + 1) % 10 == 0:
            print(f"Epoch [{epoch + 1}/{num_epochs}], Loss: {loss.item():.4f}")
    return


@app.cell
def _(X_test_tensor, criterion, model, torch, y_test_tensor):
    # Evaluamos el modelo con X_test_tensor e y_test_tensor
    model.eval()
    with torch.no_grad():
        predictions = model(X_test_tensor).squeeze()
        test_loss = criterion(predictions, y_test_tensor)
        print(f'Test Loss: {test_loss.item():.4f}')
    return


if __name__ == "__main__":
    app.run()
