import os

import psutil

try:
    import torch
except Exception:  # pragma: no cover
    torch = None


def snapshot() -> dict:
    vm = psutil.virtual_memory()
    gpu = {
        "available": False,
        "name": None,
        "utilization": None,
        "memory_used_mb": None,
        "memory_total_mb": None,
    }
    if torch is not None and torch.cuda.is_available():
        idx = torch.cuda.current_device()
        props = torch.cuda.get_device_properties(idx)
        gpu = {
            "available": True,
            "name": props.name,
            "utilization": None,
            "memory_used_mb": round(torch.cuda.memory_allocated(idx) / 1e6, 2),
            "memory_total_mb": round(props.total_memory / 1e6, 2),
        }
    return {
        "cpu_percent": psutil.cpu_percent(interval=0.05),
        "cpu_count": os.cpu_count(),
        "ram_percent": vm.percent,
        "ram_used_gb": round(vm.used / 1e9, 2),
        "ram_total_gb": round(vm.total / 1e9, 2),
        "gpu": gpu,
        "torch_cuda": bool(torch is not None and torch.cuda.is_available()),
    }
