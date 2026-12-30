"""Module 6: Deep Learning Models (PyTorch) — LSTM, GRU, BiLSTM, CNN-LSTM, Transformer."""

import copy
import math
from typing import Any, Callable, Dict, List, Optional

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset

from src.preprocessing import PreparedDataset

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")


def _set_seed(seed: int = 42) -> None:
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


class LSTMForecaster(nn.Module):
    def __init__(self, input_size: int, hidden_size: int, num_outputs: int, dropout: float = 0.2):
        super().__init__()
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=2,
            batch_first=True,
            dropout=dropout,
        )
        self.norm = nn.LayerNorm(hidden_size)
        self.head = nn.Sequential(
            nn.Dropout(dropout),
            nn.Linear(hidden_size, hidden_size // 2),
            nn.GELU(),
            nn.Linear(hidden_size // 2, num_outputs),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        out, _ = self.lstm(x)
        last = self.norm(out[:, -1, :])
        return self.head(last)


class GRUForecaster(nn.Module):
    def __init__(self, input_size: int, hidden_size: int, num_outputs: int, dropout: float = 0.2):
        super().__init__()
        self.gru = nn.GRU(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=2,
            batch_first=True,
            dropout=dropout,
        )
        self.norm = nn.LayerNorm(hidden_size)
        self.head = nn.Sequential(
            nn.Dropout(dropout),
            nn.Linear(hidden_size, hidden_size // 2),
            nn.GELU(),
            nn.Linear(hidden_size // 2, num_outputs),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        out, _ = self.gru(x)
        last = self.norm(out[:, -1, :])
        return self.head(last)


class BiLSTMForecaster(nn.Module):
    def __init__(self, input_size: int, hidden_size: int, num_outputs: int, dropout: float = 0.2):
        super().__init__()
        self.bilstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=2,
            batch_first=True,
            bidirectional=True,
            dropout=dropout,
        )
        self.attn = nn.Linear(hidden_size * 2, 1)
        self.norm = nn.LayerNorm(hidden_size * 2)
        self.head = nn.Sequential(
            nn.Dropout(dropout),
            nn.Linear(hidden_size * 2, hidden_size),
            nn.GELU(),
            nn.Linear(hidden_size, num_outputs),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        out, _ = self.bilstm(x)  # (B, T, 2H)
        weights = torch.softmax(self.attn(out), dim=1)  # (B, T, 1)
        context = torch.sum(weights * out, dim=1)
        return self.head(self.norm(context))


class CNNLSTMForecaster(nn.Module):
    def __init__(self, input_size: int, hidden_size: int, num_outputs: int, dropout: float = 0.2):
        super().__init__()
        self.conv = nn.Sequential(
            nn.Conv1d(in_channels=input_size, out_channels=hidden_size, kernel_size=3, padding=1),
            nn.BatchNorm1d(hidden_size),
            nn.GELU(),
            nn.Conv1d(in_channels=hidden_size, out_channels=hidden_size, kernel_size=3, padding=1),
            nn.BatchNorm1d(hidden_size),
            nn.GELU(),
            nn.Dropout(dropout * 0.5),
        )
        self.lstm = nn.LSTM(
            input_size=hidden_size,
            hidden_size=hidden_size,
            num_layers=1,
            batch_first=True,
        )
        self.norm = nn.LayerNorm(hidden_size)
        self.head = nn.Sequential(
            nn.Dropout(dropout),
            nn.Linear(hidden_size, hidden_size // 2),
            nn.GELU(),
            nn.Linear(hidden_size // 2, num_outputs),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        c = self.conv(x.transpose(1, 2)).transpose(1, 2)  # (B, T, H)
        out, _ = self.lstm(c)
        return self.head(self.norm(out[:, -1, :]))


class PositionalEncoding(nn.Module):
    def __init__(self, d_model: int, max_len: int = 256):
        super().__init__()
        pe = torch.zeros(max_len, d_model)
        position = torch.arange(0, max_len, dtype=torch.float).unsqueeze(1)
        div_term = torch.exp(torch.arange(0, d_model, 2).float() * (-math.log(10000.0) / d_model))
        pe[:, 0::2] = torch.sin(position * div_term)
        pe[:, 1::2] = torch.cos(position * div_term[: d_model // 2])
        self.register_buffer("pe", pe.unsqueeze(0))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return x + self.pe[:, : x.size(1), :]


class TransformerForecaster(nn.Module):
    def __init__(self, input_size: int, hidden_size: int, num_outputs: int, dropout: float = 0.2):
        super().__init__()
        d_model = max(32, (hidden_size // 4) * 4)  # divisible by nhead=4
        self.input_proj = nn.Linear(input_size, d_model)
        self.pos_enc = PositionalEncoding(d_model)
        encoder_layer = nn.TransformerEncoderLayer(
            d_model=d_model,
            nhead=4,
            dim_feedforward=d_model * 2,
            dropout=dropout,
            activation="gelu",
            batch_first=True,
            norm_first=True,
        )
        self.encoder = nn.TransformerEncoder(encoder_layer, num_layers=2, enable_nested_tensor=False)
        self.norm = nn.LayerNorm(d_model)
        self.head = nn.Sequential(
            nn.Dropout(dropout),
            nn.Linear(d_model, d_model // 2),
            nn.GELU(),
            nn.Linear(d_model // 2, num_outputs),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        h = self.pos_enc(self.input_proj(x))
        h = self.encoder(h)
        # Combine last step and mean pooling for stable sequence representation
        pooled = 0.5 * h[:, -1, :] + 0.5 * h.mean(dim=1)
        return self.head(self.norm(pooled))


def _build_dl_model(model_name: str, input_size: int, hidden_size: int, num_outputs: int) -> nn.Module:
    if model_name == "LSTM":
        return LSTMForecaster(input_size, hidden_size, num_outputs)
    if model_name == "GRU":
        return GRUForecaster(input_size, hidden_size, num_outputs)
    if model_name == "BiLSTM":
        return BiLSTMForecaster(input_size, hidden_size, num_outputs)
    if model_name == "CNN-LSTM":
        return CNNLSTMForecaster(input_size, hidden_size, num_outputs)
    if model_name == "Transformer":
        return TransformerForecaster(input_size, hidden_size, num_outputs)
    raise ValueError(f"Unknown DL model: {model_name}")


def run_dl_model(
    model_name: str,
    dataset: PreparedDataset,
    epochs: int = 25,
    hidden_size: int = 64,
    batch_size: int = 32,
    lr: float = 1e-3,
    progress_cb: Optional[Callable[[str], None]] = None,
) -> Dict[str, Any]:
    """Train a PyTorch multi-horizon sequence model with early stopping and cosine LR."""
    _set_seed(42 + hash(model_name) % 100)
    if progress_cb:
        progress_cb(f"Training {model_name} (PyTorch on {DEVICE.type.upper()}, {epochs} epochs)...")

    dl = dataset.dl_data
    horizons: List[int] = dataset.horizons
    n_feat = dl["X_train"].shape[2]
    n_out = len(horizons)

    X_train_t = torch.tensor(dl["X_train"], dtype=torch.float32)
    y_train_t = torch.tensor(dl["y_train"], dtype=torch.float32)
    X_val_t = torch.tensor(dl["X_val"], dtype=torch.float32, device=DEVICE)
    y_val_t = torch.tensor(dl["y_val"], dtype=torch.float32, device=DEVICE)
    X_test_t = torch.tensor(dl["X_test"], dtype=torch.float32, device=DEVICE)
    X_latest_t = torch.tensor(dataset.X_latest_seq, dtype=torch.float32, device=DEVICE)

    loader = DataLoader(
        TensorDataset(X_train_t, y_train_t),
        batch_size=min(batch_size, max(8, len(X_train_t) // 4)),
        shuffle=True,
    )

    model = _build_dl_model(model_name, n_feat, hidden_size, n_out).to(DEVICE)
    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=max(1, epochs))
    criterion = nn.SmoothL1Loss(beta=0.05)  # Huber loss is robust to market shocks

    train_losses: List[float] = []
    val_losses: List[float] = []
    best_val_loss = float("inf")
    best_state = copy.deepcopy(model.state_dict())
    patience = max(6, epochs // 3)
    no_improve = 0

    for epoch in range(epochs):
        model.train()
        batch_loss_sum = 0.0
        batch_count = 0
        for bx, by in loader:
            bx = bx.to(DEVICE)
            by = by.to(DEVICE)
            optimizer.zero_grad()
            pred = model(bx)
            loss = criterion(pred, by)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
            optimizer.step()
            batch_loss_sum += float(loss.item())
            batch_count += 1
        scheduler.step()

        avg_tr = batch_loss_sum / max(1, batch_count)
        train_losses.append(avg_tr)

        model.eval()
        with torch.no_grad():
            v_pred = model(X_val_t)
            v_loss = float(criterion(v_pred, y_val_t).item())
        val_losses.append(v_loss)

        if v_loss < best_val_loss - 1e-6:
            best_val_loss = v_loss
            best_state = copy.deepcopy(model.state_dict())
            no_improve = 0
        else:
            no_improve += 1
            if no_improve >= patience:
                break

    model.load_state_dict(best_state)
    model.eval()

    with torch.no_grad():
        val_ret_preds = np.clip(model(X_val_t).cpu().numpy(), -0.55, 0.85)
        test_ret_preds = np.clip(model(X_test_t).cpu().numpy(), -0.55, 0.85)
        latest_ret_pred = np.clip(model(X_latest_t).cpu().numpy()[0], -0.45, 0.75)

    last_close = dataset.last_close
    val_base_arr = dl["base_val"]
    test_base_arr = dl["base_test"]

    val_preds: Dict[int, np.ndarray] = {}
    test_preds: Dict[int, np.ndarray] = {}
    val_actual: Dict[int, np.ndarray] = {}
    val_base: Dict[int, np.ndarray] = {}
    test_actual: Dict[int, np.ndarray] = {}
    test_base: Dict[int, np.ndarray] = {}
    test_dates: Dict[int, Any] = {}
    future_prices: Dict[int, float] = {}
    future_returns: Dict[int, float] = {}

    for h_idx, h in enumerate(horizons):
        val_preds[h] = val_base_arr * (1.0 + val_ret_preds[:, h_idx])
        test_preds[h] = test_base_arr * (1.0 + test_ret_preds[:, h_idx])
        val_actual[h] = dl["actual_val"][h]
        val_base[h] = val_base_arr
        test_actual[h] = dl["actual_test"][h]
        test_base[h] = test_base_arr
        test_dates[h] = dl["dates_test"][h]

        pred_ret = float(latest_ret_pred[h_idx])
        future_prices[h] = float(last_close * (1.0 + pred_ret))
        future_returns[h] = pred_ret * 100.0

    return {
        "model_name": model_name,
        "family": "Deep Learning",
        "future_prices": future_prices,
        "future_returns_pct": future_returns,
        "val_preds": val_preds,
        "test_preds": test_preds,
        "val_actual": val_actual,
        "val_base": val_base,
        "test_actual": test_actual,
        "test_base": test_base,
        "test_dates": test_dates,
        "extra": {
            "train_losses": train_losses,
            "val_losses": val_losses,
            "epochs_run": len(train_losses),
            "device": DEVICE.type.upper(),
            "best_val_loss": best_val_loss,
        },
    }
