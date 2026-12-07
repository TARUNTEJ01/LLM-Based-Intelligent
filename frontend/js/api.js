// Smart Auto-Detecting API Client for Intelligent Tutoring System

var CACHED_API_BASE = null;

async function getApiBase() {
    if (CACHED_API_BASE) return CACHED_API_BASE;

    var candidates = [];
    if (window.location.origin && window.location.origin.startsWith("http")) {
        candidates.push(window.location.origin);
    }
    candidates.push(
        "http://127.0.0.1:8000",
        "http://127.0.0.1:8001",
        "http://127.0.0.1:8002",
        "http://127.0.0.1:8003",
        "http://localhost:8000"
    );

    for (var i = 0; i < candidates.length; i++) {
        var base = candidates[i];
        try {
            var controller = new AbortController();
            var timeoutId = setTimeout(() => controller.abort(), 1200);
            var res = await fetch(base + "/health", { signal: controller.signal });
            clearTimeout(timeoutId);
            if (res.ok) {
                CACHED_API_BASE = base;
                return base;
            }
        } catch (e) {
            continue;
        }
    }

    return window.location.origin.startsWith("http") ? window.location.origin : "http://127.0.0.1:8000";
}

async function apiRequest(endpoint, method, body) {
    if (!method) method = "GET";
    var base = await getApiBase();
    var options = {
        method: method,
        headers: { "Content-Type": "application/json" }
    };
    if (body) {
        options.body = JSON.stringify(body);
    }

    var res = await fetch(base + endpoint, options);
    var data = await res.json();
    return { ok: res.ok, status: res.status, data: data };
}

