"""Salvamento do progresso e das configurações em arquivos JSON (pasta dados/)."""
import json

from . import settings as S

PROGRESS_FILE = S.SAVE_DIR / "progresso.json"
CONFIG_FILE = S.SAVE_DIR / "config.json"

DEFAULT_PROGRESS = {
    "level": 0,           # índice da fase atual (0 a 3)
    "fragments": 0,       # fragmentos estelares recuperados
    "coins": 0,
    "score": 0,
    "deaths": 0,
    "frames": 0,          # tempo de jogo, em quadros
    "checkpoint": None,   # índice do último ponto de controle na fase atual
    "collected": [],      # moedas/poções já coletadas na fase atual
}
DEFAULT_CONFIG = {"music_volume": 0.6, "sfx_volume": 0.8, "fullscreen": False}


def _web_storage():
    """Armazenamento do navegador (localStorage), usado só na versão web."""
    import platform                      # no pygbag este módulo dá acesso à página
    return platform.window.localStorage


def _load_text(path):
    """Lê o texto salvo: do navegador na versão web, de arquivo no computador."""
    if S.WEB:
        try:
            value = _web_storage().getItem("leo_" + path.name)
            text = str(value) if value else ""
            return text if text.startswith("{") else None
        except Exception:                # noqa: BLE001 - navegador sem armazenamento
            return None
    with open(path, "r", encoding="utf-8") as handle:
        return handle.read()


def _read(path, default):
    data = dict(default)
    try:
        loaded = json.loads(_load_text(path) or "")
        if isinstance(loaded, dict):
            for key in default:
                if key in loaded and isinstance(loaded[key], type(default[key])) \
                        or (key in loaded and default[key] is None):
                    data[key] = loaded[key]
    except (OSError, ValueError):
        pass
    return data


def _write(path, data):
    if S.WEB:
        try:
            _web_storage().setItem("leo_" + path.name, json.dumps(data, ensure_ascii=False))
            return True
        except Exception:                # noqa: BLE001
            return False
    try:
        S.SAVE_DIR.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(data, handle, ensure_ascii=False, indent=2)
        return True
    except OSError:
        return False        # sem permissão de escrita: o jogo continua sem salvar


def new_progress():
    data = dict(DEFAULT_PROGRESS)
    data["collected"] = []
    return data


def has_save():
    if S.WEB:
        return _load_text(PROGRESS_FILE) is not None
    return PROGRESS_FILE.is_file()


def load_progress():
    data = _read(PROGRESS_FILE, DEFAULT_PROGRESS)
    data["level"] = max(0, min(int(data["level"]), len(S.LEVELS) - 1))
    data["collected"] = list(data["collected"])
    if not isinstance(data["checkpoint"], int):
        data["checkpoint"] = None
    return data


def save_progress(progress):
    return _write(PROGRESS_FILE, progress)


def clear_progress():
    if S.WEB:
        try:
            _web_storage().removeItem("leo_" + PROGRESS_FILE.name)
        except Exception:                # noqa: BLE001
            pass
        return
    try:
        PROGRESS_FILE.unlink()
    except OSError:
        pass


def load_config():
    data = _read(CONFIG_FILE, DEFAULT_CONFIG)
    for key in ("music_volume", "sfx_volume"):
        data[key] = max(0.0, min(float(data[key]), 1.0))
    return data


def save_config(config):
    return _write(CONFIG_FILE, config)
