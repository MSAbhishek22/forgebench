"""LLM access probe.

The plan uses Groq/Gemini (via the user's local connector proxies on
:8793 / :8794) in exactly two places: drafting requirements prose and
drafting implementations. The deterministic core never depends on
them. This module only reports availability; tonight both proxies are
unreachable from this machine, so the factory runs in deterministic
template mode and says so. No keys are read or stored here.
"""
import socket

_PROXIES = {"groq": ("127.0.0.1", 8793), "gemini": ("127.0.0.1", 8794)}


def llm_availability(timeout_s=1.0):
    status = {}
    for name, (host, port) in _PROXIES.items():
        try:
            with socket.create_connection((host, port), timeout=timeout_s):
                status[name] = True
        except OSError:
            status[name] = False
    return status


def generation_mode():
    status = llm_availability()
    if any(status.values()):
        return "llm-assisted (proxies reachable: %s)" % (
            ", ".join(k for k, v in status.items() if v),)
    return "deterministic template mode (no LLM proxy reachable)"
