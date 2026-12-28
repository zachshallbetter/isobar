"""Shared interval eligibility for worker reports and IBS-0003 evidence."""
MAX_COUNTER = (1 << 53) - 1


def interval_error(elapsed_ns):
    if type(elapsed_ns) is not int:
        return "invalid_elapsed_type"
    if elapsed_ns < 0:
        return "clock_regressed"
    if elapsed_ns > MAX_COUNTER:
        return "elapsed_out_of_range"
    return None


def interval_status(elapsed_ns):
    if interval_error(elapsed_ns) is not None:
        return "error"
    return "resolution_limited" if elapsed_ns == 0 else "ok"
