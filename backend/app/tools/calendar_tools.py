from langchain_core.tools import tool
from app.services import calendar_service

@tool
def get_events(start_time: str, end_time: str) -> list:
    """
    Retrieve calendar events within a given time range.
    Times must be ISO 8601 strings with timezone offsets.
    """

    return calendar_service.get_events(
        start_time, end_time
    )

@tool
def check_availability(
    start_time: str,
    end_time: str
) -> dict:
    """
    Check whether a requested time range is free or busy.
    Times must include timezone offsets.
    """

    return calendar_service.check_availability(
        start_time, end_time
    )

@tool
def find_free_slots(
    date: str,
    duration_minutes: int,
    timezone: str = "Asia/Kolkata"
) -> list:
    """
    Find available meeting slots for a given date
    and duration. Date must be in YYYY-MM-DD format.
    """

    return calendar_service.find_free_slots(
        date, duration_minutes, timezone
    )

@tool
def create_event(
    title: str,
    start_time: str,
    end_time: str,
    description: str = "",
    timezone: str = "Asia/Kolkata"
) -> dict:
    """
    Create a calendar event when explicitly requested.
    Validates scheduling rules and checks for conflicts.
    Times must include timezone offsets.
    """

    return calendar_service.create_event(
        title,
        start_time,
        end_time,
        description,
        timezone
    )

@tool
def reschedule_event(
    event_id: str,
    new_start_time: str,
    timezone: str = "Asia/Kolkata"
) -> dict:
    """
    Reschedule an existing event while preserving
    its original duration. Requires a valid event ID.
    New start time must include a timezone offset.
    """

    return calendar_service.reschedule_event(
        event_id, new_start_time, timezone
    )

@tool
def delete_event(event_id: str) -> dict:
    """
    Cancel an existing calendar event.
    Use only when the user explicitly requests
    cancellation and the event is unambiguously identified.
    """

    return calendar_service.delete_event(event_id)

calendar_tools = [
    get_events,
    check_availability,
    find_free_slots,
    create_event,
    reschedule_event,
    delete_event
]