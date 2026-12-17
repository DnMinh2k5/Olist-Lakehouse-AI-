# -*- coding: utf-8 -*-
"""
N2_bo_sung_STL.py
Phân rã chuỗi thời gian theo ngày bằng thuật toán STL (Seasonal-Trend decomposition using LOESS)
theo Cleveland et al. (1990), phục vụ bổ sung mục 5.5 (Khuynh hướng & Mùa vụ) cho Nhóm 2.

Đầu vào:
    data/olist_dw.db  (bảng fact_sales JOIN dim_date, điều kiện f.is_valid_sale = 1, 01/01/2017 – 31/08/2018)
Đầu ra:
    assets/charts/upgrade_stl_decomposition.png
    Báo cáo console: Độ mạnh xu hướng F_T, độ mạnh mùa vụ F_S, biên độ ngày trong tuần, Top-5 bất thường phần dư.
"""

import os
import sqlite3
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "olist_dw.db")
OUT_PNG = os.path.join(BASE_DIR, "assets", "charts", "upgrade_stl_decomposition.png")

NAVY = "#0B2545"
ROYAL = "#1D5FA8"
GREEN = "#2E7D4F"
ORANGE = "#D9731A"
RED = "#B23A3A"
SOFT_BLUE = "#EAF2FB"
TEXT_DARK = "#1E293B"


def _loess_1d(x: np.ndarray, y: np.ndarray, x0: float, span: int, weights: np.ndarray) -> float:
    """Weighted local linear regression tại điểm x0 dùng nhân tricube (Cleveland 1979)."""
    n = len(x)
    k = min(n, max(3, int(np.ceil(span * n)) if span <= 1 else int(span)))
    dist = np.abs(x - x0)
    max_d = np.partition(dist, k - 1)[k - 1]
    if max_d == 0:
        max_d = 1.0
    u = np.clip(dist / (max_d * 1.0001), 0.0, 1.0)
    w = ((1.0 - u ** 3) ** 3) * weights
    if np.sum(w > 0) < 2:
        return float(np.average(y, weights=np.maximum(weights, 1e-8)))

    dx = x - x0
    sw = np.sum(w)
    sx = np.sum(w * dx)
    sxx = np.sum(w * dx * dx)
    sy = np.sum(w * y)
    sxy = np.sum(w * dx * y)
    denom = sw * sxx - sx * sx
    if abs(denom) < 1e-12:
        return float(sy / sw)
    return float((sxx * sy - sx * sxy) / denom)


def _smooth_series(y: np.ndarray, span: int, weights: np.ndarray) -> np.ndarray:
    n = len(y)
    x = np.arange(n, dtype=float)
    return np.array([_loess_1d(x, y, float(i), span, weights) for i in range(n)], dtype=float)


def robust_stl(
    series: np.ndarray,
    period: int = 7,
    s_window: int = 15,
    t_window: int = 45,
    n_inner: int = 2,
    n_outer: int = 6,
):
    """
    Ưu tiên statsmodels.tsa.seasonal.STL nếu môi trường đã cài statsmodels;
    nếu không, chạy đúng vòng lặp trong/ngoài Robust STL (Cleveland et al., 1990).
    """
    try:
        from statsmodels.tsa.seasonal import STL

        res = STL(series, period=period, seasonal=s_window, trend=t_window, robust=True).fit()
        return np.asarray(res.trend), np.asarray(res.seasonal), np.asarray(res.resid), "statsmodels.STL"
    except Exception:
        pass

    n = len(series)
    y = np.asarray(series, dtype=float)
    trend = np.zeros(n, dtype=float)
    seasonal = np.zeros(n, dtype=float)
    rw = np.ones(n, dtype=float)

    for _outer in range(n_outer):
        for _inner in range(n_inner):
            detrended = y - trend
            c_tilde = np.empty(n, dtype=float)
            for m in range(period):
                idx = np.arange(m, n, period)
                c_tilde[idx] = _smooth_series(
                    detrended[idx],
                    span=min(len(idx), max(5, s_window)),
                    weights=rw[idx],
                )

            # Lọc thông thấp (MA_p -> MA_p -> MA_3 -> LOESS) loại trôi xu hướng khỏi thành phần mùa
            s_c = pd.Series(c_tilde)
            lp = s_c.rolling(period, center=True, min_periods=1).mean()
            lp = lp.rolling(period, center=True, min_periods=1).mean()
            lp = lp.rolling(3, center=True, min_periods=1).mean().to_numpy()
            l_smooth = _smooth_series(lp, span=t_window, weights=np.ones(n))

            seasonal = c_tilde - l_smooth
            seasonal -= np.mean(seasonal)
            trend = _smooth_series(y - seasonal, span=t_window, weights=rw)

        resid = y - trend - seasonal
        h = 6.0 * np.median(np.abs(resid))
        if h < 1e-9:
            break
        u = np.clip(np.abs(resid) / h, 0.0, 1.0)
        rw = (1.0 - u ** 2) ** 2

    resid = y - trend - seasonal
    return trend, seasonal, resid, "Robust LOESS-STL (Cleveland 1990)"


def run_stl_analysis(save_chart: bool = True):
    con = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query(
        """
        SELECT d.full_date, COUNT(DISTINCT f.order_id) AS orders, SUM(f.price) AS revenue
        FROM fact_sales f
        JOIN dim_date d ON f.date_key = d.date_key
        WHERE d.full_date BETWEEN '2017-01-01' AND '2018-08-31'
          AND f.is_valid_sale = 1
        GROUP BY d.full_date
        ORDER BY d.full_date
        """,
        con,
    )
    con.close()

    df["full_date"] = pd.to_datetime(df["full_date"])
    full_idx = pd.date_range("2017-01-01", "2018-08-31", freq="D")
    df = df.set_index("full_date").reindex(full_idx, fill_value=0).rename_axis("date").reset_index()

    y = df["orders"].to_numpy(dtype=float)
    trend, seasonal, resid, engine = robust_stl(y, period=7, s_window=15, t_window=45)
    df["trend"] = trend
    df["seasonal"] = seasonal
    df["resid"] = resid

    # Thước đo độ mạnh Xu hướng & Mùa vụ (Wang, Smith & Hyndman, 2006)
    f_t = max(0.0, 1.0 - np.var(resid) / np.var(trend + resid))
    f_s = max(0.0, 1.0 - np.var(resid) / np.var(seasonal + resid))
    res_std = float(np.std(resid, ddof=1))
    df["z_resid"] = df["resid"] / res_std

    # Nhịp mùa vụ trung bình theo ngày trong tuần
    df["weekday"] = df["date"].dt.day_of_week
    wd_names = ["Thứ 2", "Thứ 3", "Thứ 4", "Thứ 5", "Thứ 6", "Thứ 7", "CN"]
    wd_mean = df.groupby("weekday")["seasonal"].mean()

    print("=== KẾT QUẢ PHÂN RÃ STL (01/01/2017 – 31/08/2018) ===")
    print(f"Thuật toán         : {engine} | Số ngày: {len(df)} | Tổng đơn hợp lệ: {int(df['orders'].sum()):,}")
    print(f"Độ mạnh Xu hướng F_T: {f_t:.3f} ({f_t * 100:.1f}%)")
    print(f"Độ mạnh Mùa vụ  F_S: {f_s:.3f} ({f_s * 100:.1f}%)")
    print(f"Độ lệch chuẩn phần dư: {res_std:.2f} đơn/ngày")
    print("\n--- Tác động mùa vụ trung bình theo thứ ---")
    for idx, val in wd_mean.items():
        print(f"  {wd_names[int(idx)]:<6}: {val:+6.2f} đơn/ngày")

    top5 = df.reindex(df["z_resid"].abs().sort_values(ascending=False).index).head(5)
    print("\n--- Top 5 ngày bất thường trên thành phần Phần dư (|Z|) ---")
    for _, r in top5.iterrows():
        print(
            f"  {r['date'].strftime('%d/%m/%Y')} | Thực tế: {int(r['orders']):4d} | "
            f"Trend: {r['trend']:6.1f} | Seasonal: {r['seasonal']:+5.1f} | "
            f"Residual: {r['resid']:+7.1f} | Z = {r['z_resid']:+5.2f}"
        )

    if save_chart:
        os.makedirs(os.path.dirname(OUT_PNG), exist_ok=True)
        plt.rcParams["font.sans-serif"] = ["Calibri", "Segoe UI", "DejaVu Sans"]
        plt.rcParams["axes.unicode_minus"] = False

        fig, axes = plt.subplots(4, 1, figsize=(8.8, 5.2), dpi=200, sharex=True, facecolor="white")
        dates = df["date"]

        axes[0].plot(dates, y, color=NAVY, linewidth=0.95)
        axes[0].set_ylabel("Thực tế\n(đơn/ngày)", fontsize=9, fontweight="bold", color=NAVY)
        axes[0].set_title(
            f"Phân rã STL (chu kỳ tuần P = 7, Robust) · Độ mạnh Xu hướng $F_T={f_t:.2f}$ · Mùa vụ $F_S={f_s:.2f}$",
            fontsize=10.8,
            fontweight="bold",
            color=NAVY,
            pad=8,
        )

        plateau_mask = (df["date"] >= "2018-03-01") & (df["date"] <= "2018-07-31")
        trend_plateau = float(np.mean(trend[plateau_mask]))
        axes[1].plot(dates, trend, color=ROYAL, linewidth=2.1)
        axes[1].fill_between(dates, trend, color=SOFT_BLUE, alpha=0.55)
        axes[1].set_ylim(0, trend.max() * 1.24)
        axes[1].set_ylabel("Xu hướng\n(Trend)", fontsize=9, fontweight="bold", color=ROYAL)
        axes[1].text(
            pd.Timestamp("2018-02-15"),
            trend.max() * 1.07,
            f"Đi ngang 03–07/2018 (~{trend_plateau:.0f} đơn/ngày)",
            fontsize=8.3,
            color=ROYAL,
            fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=ROYAL, alpha=0.95),
        )

        max_wd = wd_names[int(wd_mean.idxmax())]
        min_wd = wd_names[int(wd_mean.idxmin())]
        wd_hi = f"{wd_mean.max():+.1f}".replace(".", ",")
        wd_lo = f"{wd_mean.min():+.1f}".replace(".", ",")
        axes[2].plot(dates, seasonal, color=GREEN, linewidth=0.95)
        axes[2].axhline(0, color="#94A3B8", lw=0.7, ls="--")
        axes[2].set_ylim(seasonal.min() * 1.15, seasonal.max() * 1.22)
        axes[2].set_ylabel("Mùa vụ tuần\n(Seasonal)", fontsize=9, fontweight="bold", color=GREEN)
        axes[2].text(
            pd.Timestamp("2017-01-12"),
            seasonal.max() * 0.72,
            f"Đỉnh {max_wd}: {wd_hi} đơn | Đáy {min_wd}: {wd_lo} đơn",
            fontsize=8.2,
            color=GREEN,
            fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.22", fc="#EDF7F1", ec=GREEN, lw=0.7),
        )

        bf_idx = int(np.argmax(resid))
        bf_date = df.loc[bf_idx, "date"].strftime("%d/%m/%Y")
        bf_obs_vn = f"{int(y[bf_idx]):,}".replace(",", ".")
        bf_res = float(resid[bf_idx])
        axes[3].vlines(dates, 0, resid, color="#64748B", linewidth=0.75, alpha=0.8)
        axes[3].axhline(3 * res_std, color=ORANGE, lw=0.9, ls="--")
        axes[3].axhline(-3 * res_std, color=ORANGE, lw=0.9, ls="--")
        axes[3].scatter([df.loc[bf_idx, "date"]], [bf_res], color=RED, s=42, zorder=5)
        axes[3].annotate(
            f"Black Friday {bf_date}\nThực tế {bf_obs_vn} đơn (phần dư +{bf_res:.0f})",
            xy=(df.loc[bf_idx, "date"], bf_res),
            xytext=(pd.Timestamp("2017-05-15"), bf_res * 0.72),
            fontsize=8.3,
            fontweight="bold",
            color=RED,
            bbox=dict(boxstyle="round,pad=0.25", fc="#FDECEC", ec=RED, lw=0.8),
            arrowprops=dict(arrowstyle="->", color=RED, lw=1.1),
        )
        axes[3].set_ylabel("Phần dư\n(Residual)", fontsize=9, fontweight="bold", color=RED)

        for ax in axes:
            ax.grid(axis="y", linestyle="--", alpha=0.35, color="#CBD5E1")
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)
            ax.tick_params(labelsize=8.5, colors=TEXT_DARK)

        axes[3].xaxis.set_major_locator(mdates.MonthLocator(interval=2))
        axes[3].xaxis.set_major_formatter(mdates.DateFormatter("%m/%Y"))
        plt.xticks(fontsize=8.8)
        plt.tight_layout()
        fig.savefig(OUT_PNG, dpi=200)
        plt.close(fig)
        print(f"\nĐã xuất biểu đồ: {OUT_PNG}")


if __name__ == "__main__":
    run_stl_analysis(save_chart=True)
