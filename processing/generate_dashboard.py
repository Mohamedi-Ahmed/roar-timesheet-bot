# processing/generate_dashboard.py
from pathlib import Path
import pandas as pd

# ---------- helpers ----------
def _normalize_cols(df: pd.DataFrame) -> pd.DataFrame:
    def fix_apostrophe(s: str) -> str:
        return s.replace("’", "'") if isinstance(s, str) else s
    df.columns = [fix_apostrophe(c) for c in df.columns]
    df.columns = df.columns.str.strip().str.lower()
    return df

def _resolve_col(df: pd.DataFrame, candidates: list[str]) -> str:
    cols = list(df.columns)
    for cand in candidates:
        c = cand.strip().lower().replace("’", "'")
        if c in df.columns:
            return c
    raise KeyError(
        f"Impossible de trouver une colonne parmi {candidates}. "
        f"Colonnes disponibles: {cols}"
    )

# ---------- API ----------
def generate_pivot_tables(ts_df: pd.DataFrame, merged_mts: pd.DataFrame):
    """Construit les 3 TCD: Missing / Not Approved / Unsubmitted."""
    ts_df = _normalize_cols(ts_df.copy())
    merged_mts = _normalize_cols(merged_mts.copy())

    # Colonnes Missing (après mapping)
    missing_hours_col = _resolve_col(merged_mts, ["missing hours"])
    name_col          = _resolve_col(merged_mts, ["name"])
    week_col_mts      = _resolve_col(merged_mts, ["week commencing"])

    tcd_missing = pd.pivot_table(
        merged_mts,
        index=[name_col, week_col_mts],
        values=missing_hours_col,
        aggfunc="sum",
        margins=True, margins_name="Total"
    ).reset_index()

    # Colonnes Timesheet
    status_col        = _resolve_col(ts_df, ["timesheet entry status"])
    duration_col      = _resolve_col(ts_df, ["duration"])
    approver_col      = _resolve_col(ts_df, ["approver"])
    reported_by_col   = _resolve_col(ts_df, ["reported by"])
    reported_date_col = _resolve_col(ts_df, ["reported date"])

    tcd_not_approved = (
        ts_df[ts_df[status_col].astype(str).str.lower() == "not approved"]
        .pivot_table(
            index=[approver_col, reported_by_col],
            values=duration_col,
            aggfunc="sum",
            margins=True, margins_name="Total"
        )
        .reset_index()
    )

    tcd_unsubmitted = (
        ts_df[ts_df[status_col].astype(str).str.lower() == "unsubmitted"]
        .pivot_table(
            index=[approver_col, reported_by_col, reported_date_col],
            values=duration_col,
            aggfunc="sum",
            margins=True, margins_name="Total"
        )
        .reset_index()
    )

    return tcd_missing, tcd_not_approved, tcd_unsubmitted

def export_dashboard(ts_df: pd.DataFrame,
                     tcd_missing: pd.DataFrame,
                     tcd_not_approved: pd.DataFrame,
                     tcd_unsubmitted: pd.DataFrame,
                     export_dir: Path):
    """
    Exporte:
      - timesheets (brut)
      - missing_timesheets (TCD Missing)
      - not_approved (TCD)
      - unsubmitted (TCD)
      - dashboard (totaux)
    """
    export_dir.mkdir(parents=True, exist_ok=True)
    out = export_dir / "roar_dashboard.xlsx"

    # Totaux Dashboard
    ts_norm = _normalize_cols(ts_df.copy())
    status_col = _resolve_col(ts_norm, ["timesheet entry status"])

    total_unsubmitted_rows = (ts_norm[status_col].astype(str).str.lower() == "unsubmitted").sum()
    total_not_approved_rows = (ts_norm[status_col].astype(str).str.lower() == "not approved").sum()

    total_missing_hours = 0
    if not tcd_missing.empty:
        name_like = tcd_missing.columns[0]     # première colonne d'index du TCD
        mh_like   = tcd_missing.columns[-1]    # valeur agrégée
        is_total  = tcd_missing[name_like].astype(str).str.lower() == "total"
        if is_total.any():
            total_missing_hours = tcd_missing.loc[is_total, mh_like].values[0]

    dashboard_df = pd.DataFrame({
        "KPI": ["Unsubmitted (rows)", "Not Approved (rows)", "Missing Hours (sum)"],
        "Total": [total_unsubmitted_rows, total_not_approved_rows, total_missing_hours]
    })

    with pd.ExcelWriter(out, engine="xlsxwriter") as writer:
        ts_df.to_excel(writer, index=False, sheet_name="timesheets")
        tcd_missing.to_excel(writer, index=False, sheet_name="missing_timesheets")
        tcd_not_approved.to_excel(writer, index=False, sheet_name="not_approved")
        tcd_unsubmitted.to_excel(writer, index=False, sheet_name="unsubmitted")
        dashboard_df.to_excel(writer, index=False, sheet_name="dashboard")

    print(f"Dashboard exporté: {out}")
