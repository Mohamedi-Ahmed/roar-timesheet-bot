# processing/merge_timesheets.py
from pathlib import Path
import pandas as pd

# ---------- helpers ----------
def _normalize_cols(df: pd.DataFrame) -> pd.DataFrame:
    """Unifie les en-têtes (apostrophes, trim, minuscule)."""
    def fix_apostrophe(s: str) -> str:
        return s.replace("’", "'") if isinstance(s, str) else s
    df.columns = [fix_apostrophe(c) for c in df.columns]
    df.columns = df.columns.str.strip().str.lower()
    return df

def _resolve_col(df: pd.DataFrame, candidates: list[str]) -> str:
    """Retourne la vraie colonne (normalisée) parmi des alias possibles."""
    cols = list(df.columns)
    for cand in candidates:
        c = cand.strip().lower().replace("’", "'")
        if c in df.columns:
            return c
    raise KeyError(
        f"Impossible de trouver une colonne parmi {candidates}. "
        f"Colonnes disponibles: {cols}"
    )

def _looks_like_timesheet(df: pd.DataFrame) -> bool:
    cols = set(df.columns)
    return any(c in cols for c in {"timesheet entry status", "altair user id", "reported by"})

def _looks_like_missing(df: pd.DataFrame) -> bool:
    cols = set(df.columns)
    return any(c in cols for c in {"missing hours", "user's altair code", "timesheets required"})

# ---------- API ----------
def load_reports(path_a: Path, path_b: Path):
    """
    Charge deux XLSX et détecte automatiquement lequel est Timesheet
    et lequel est Missing, quel que soit l'ordre fourni.
    """
    df_a = pd.read_excel(path_a, sheet_name=0)
    df_b = pd.read_excel(path_b, sheet_name=0)
    df_a = _normalize_cols(df_a)
    df_b = _normalize_cols(df_b)

    a_ts, a_miss = _looks_like_timesheet(df_a), _looks_like_missing(df_a)
    b_ts, b_miss = _looks_like_timesheet(df_b), _looks_like_missing(df_b)

    if a_ts and b_miss:
        ts_df, mts_df = df_a, df_b
    elif a_miss and b_ts:
        ts_df, mts_df = df_b, df_a
    else:
        raise RuntimeError(
            "Impossible d’identifier Timesheet vs Missing.\n"
            f"- {path_a.name}: {list(df_a.columns)[:8]}...\n"
            f"- {path_b.name}: {list(df_b.columns)[:8]}...\n"
            "Indicateurs attendus: TS contient 'timesheet entry status' / 'altair user id'; "
            "Missing contient 'missing hours' / \"user's altair code\"."
        )
    return ts_df, mts_df

def merge_missing_with_ts(ts_df: pd.DataFrame, mts_df: pd.DataFrame) -> pd.DataFrame:
    """
    Joint le Missing avec le Timesheet sur :
    Missing: \"User's Altair Code\"  <->  Timesheet: \"Altair User Id\"
    (avec normalisation/casting).
    """
    # Les DF fournis par load_reports sont déjà normalisés en lower, on résout les colonnes
    ts_user_id_col    = _resolve_col(ts_df,  ["altair user id", "altair_user_id", "altair userid"])
    mts_user_code_col = _resolve_col(mts_df, ["user's altair code", "users altair code", "altair code"])

    ts_df[ts_user_id_col]     = ts_df[ts_user_id_col].astype(str).str.strip()
    mts_df[mts_user_code_col] = mts_df[mts_user_code_col].astype(str).str.strip()

    merged = mts_df.merge(
        ts_df,
        how="left",
        left_on=mts_user_code_col,
        right_on=ts_user_id_col,
        suffixes=("", "_ts")
    )
    return merged
