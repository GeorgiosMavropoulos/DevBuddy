GEMINI_ERROR_MAP: dict[tuple[int, str], dict] = {
    (400, "INVALID_ARGUMENT"): {
        "retryable": False,
        "cause": "Malformed JSON, unsupported parameter, or token limit exceeded.",
        "action": "Check request payload and model limits.",
    },
    (400, "FAILED_PRECONDITION"): {
        "retryable": False,
        "cause": "Free tier unavailable in region or billing not enabled.",
        "action": "Enable billing in Google AI Studio or Google Cloud.",
    },
    (400, "parameter_unknown"): {
        "retryable": False,
        "cause": "Unrecognized or deprecated parameter in config.",
        "action": "Remove invalid fields from GenerateContentConfig.",
    },
    (401, "UNAUTHENTICATED"): {
        "retryable": False,
        "cause": "Missing, invalid, or expired GEMINI_API_KEY.",
        "action": "Verify API key or OAuth credentials.",
    },
    (402, "payment_required"): {
        "retryable": False,
        "cause": "Billing issue or insufficient prepaid credits.",
        "action": "Check Google Cloud billing status.",
    },
    (403, "PERMISSION_DENIED"): {
        "retryable": False,
        "cause": "API key lacks access to model, tuned resource, or IP/referrer.",
        "action": "Check API key restrictions and IAM permissions.",
    },
    (404, "NOT_FOUND"): {
        "retryable": False,
        "cause": "Invalid/retired model name or missing file/cache URI.",
        "action": "Verify the exact model ID.",
    },
    (409, "ABORTED"): {
        "retryable": True,
        "cause": "Resource state conflict (e.g., concurrent cache update).",
        "action": "Fetch latest state and retry once.",
    },
    (416, "out_of_range"): {
        "retryable": False,
        "cause": "Numeric parameter outside allowed bounds.",
        "action": "Clamp parameter values within model limits.",
    },
    (429, "RESOURCE_EXHAUSTED"): {
        "retryable": True,
        "cause": "Rate limit (RPM/TPM) or daily quota exceeded.",
        "action": "Retry with exponential backoff; halt if daily quota is hit.",
    },
    (499, "CANCELLED"): {
        "retryable": False,
        "cause": "Client closed connection or timed out before completion.",
        "action": "Check local network or client timeout settings.",
    },
    (500, "INTERNAL"): {
        "retryable": True,
        "cause": "Unexpected internal error on Google's backend.",
        "action": "Retry with backoff; reduce context size if persistent.",
    },
    (501, "UNIMPLEMENTED"): {
        "retryable": False,
        "cause": "Requested feature/tool not supported by this model.",
        "action": "Switch model or remove unsupported feature.",
    },
    (503, "UNAVAILABLE"): {
        "retryable": True,
        "cause": "Model temporarily overloaded or under maintenance.",
        "action": "Retry with exponential backoff or fallback to another model.",
    },
    (504, "DEADLINE_EXCEEDED"): {
        "retryable": True,
        "cause": "Request exceeded server or client timeout deadline.",
        "action": "Increase timeout, use streaming, or retry.",
    },
}