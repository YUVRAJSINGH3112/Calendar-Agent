from app.services.google_auth import get_calendar_client
from app.config import GOOGLE_CALENDAR_ID
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo


def get_events(start_time: str, end_time: str) -> list:

    service = get_calendar_client()

    response = service.events().list(
        calendarId=GOOGLE_CALENDAR_ID,
        timeMin=start_time,
        timeMax=end_time,
        singleEvents=True,
        orderBy="startTime"
    ).execute()

    return response.get("items", [])

def check_availability(start_time: str, end_time: str) -> dict:

    service = get_calendar_client()

    response = service.freebusy().query(
        body={
            "timeMin": start_time,
            "timeMax": end_time,
            "items": [
                {"id": GOOGLE_CALENDAR_ID}
            ]
        }
    ).execute()

    calendar = response["calendars"][GOOGLE_CALENDAR_ID]

    if calendar.get("errors"):
        raise RuntimeError("Unable to check calendar availability")

    busy_slots = calendar.get("busy", [])

    return {
        "available": len(busy_slots) == 0,
        "busy_slots": busy_slots
    }

def find_free_slots(
    date: str,
    duration_minutes: int,
    timezone: str = "Asia/Kolkata"
) -> list:

    if duration_minutes <= 0:
        raise ValueError("Duration must be positive")

    tz = ZoneInfo(timezone)

    day = datetime.strptime(date, "%Y-%m-%d")

    if day.weekday() >= 5:
        return []

    start = day.replace(hour=9, tzinfo=tz)
    end = day.replace(hour=18, tzinfo=tz)

    start = max(start, datetime.now(tz))

    if start >= end:
        return []

    duration = timedelta(minutes=duration_minutes)

    result = check_availability(
        start.isoformat(),
        end.isoformat()
    )

    busy_slots = sorted(
        result["busy_slots"],
        key=lambda slot: datetime.fromisoformat(
            slot["start"].replace("Z", "+00:00")
        )
    )

    free_slots = []
    current = start

    for busy in busy_slots:

        busy_start = datetime.fromisoformat(
            busy["start"].replace("Z", "+00:00")
        )

        busy_end = datetime.fromisoformat(
            busy["end"].replace("Z", "+00:00")
        )

        while current + duration <= min(busy_start, end):

            free_slots.append({
                "start": current.isoformat(),
                "end": (current + duration).isoformat()
            })

            current += duration

        current = max(current, busy_end.astimezone(tz))

    while current + duration <= end:

        free_slots.append({
            "start": current.isoformat(),
            "end": (current + duration).isoformat()
        })

        current += duration

    return free_slots[:3]

def validate_event_time(
    start_time: str,
    end_time: str,
    timezone: str = "Asia/Kolkata"
) -> None:

    tz = ZoneInfo(timezone)

    start = datetime.fromisoformat(start_time)
    end = datetime.fromisoformat(end_time)

    if start.tzinfo is None or end.tzinfo is None:
        raise ValueError("Timezone offset is required")

    start = start.astimezone(tz)
    end = end.astimezone(tz)

    if start >= end:
        raise ValueError("End time must be after start time")

    if start < datetime.now(tz):
        raise ValueError("Cannot schedule events in the past")

    if start.date() != end.date():
        raise ValueError("Meeting must end on the same day")

    if start.weekday() >= 5:
        raise ValueError("Cannot schedule meetings on weekends")

    working_start = start.replace(
        hour=9, minute=0, second=0, microsecond=0
    )

    working_end = start.replace(
        hour=18, minute=0, second=0, microsecond=0
    )

    if start < working_start or end > working_end:
        raise ValueError("Meeting must be within working hours")


def create_event(
    title: str,
    start_time: str,
    end_time: str,
    description: str = "",
    timezone: str = "Asia/Kolkata"
) -> dict:

    if not title.strip():
        raise ValueError("Event title is required")

    validate_event_time(start_time, end_time, timezone)

    availability = check_availability(start_time, end_time)

    if not availability["available"]:

        start = datetime.fromisoformat(start_time)
        end = datetime.fromisoformat(end_time)

        duration = int((end - start).total_seconds() / 60)

        date = start.astimezone(
            ZoneInfo(timezone)
        ).date().isoformat()

        return {
            "success": False,
            "message": "Requested slot is busy",
            "alternative_slots": find_free_slots(
                date, duration, timezone
            )
        }

    service = get_calendar_client()

    event_body = {
        "summary": title,
        "description": description,
        "start": {
            "dateTime": start_time,
            "timeZone": timezone
        },
        "end": {
            "dateTime": end_time,
            "timeZone": timezone
        }
    }

    event = service.events().insert(
        calendarId=GOOGLE_CALENDAR_ID,
        body=event_body
    ).execute()

    return {
        "success": True,
        "message": "Event created successfully",
        "event_id": event["id"],
        "title": event["summary"],
        "start": event["start"],
        "end": event["end"],
        "link": event.get("htmlLink")
    }

def get_event(event_id: str) -> dict:

    service = get_calendar_client()

    return service.events().get(
        calendarId=GOOGLE_CALENDAR_ID,
        eventId=event_id
    ).execute()


def reschedule_event(
    event_id: str,
    new_start_time: str,
    timezone: str = "Asia/Kolkata"
) -> dict:

    event = get_event(event_id)

    if "dateTime" not in event["start"]:
        raise ValueError("All-day events are not supported")

    old_start = datetime.fromisoformat(
        event["start"]["dateTime"]
    )

    old_end = datetime.fromisoformat(
        event["end"]["dateTime"]
    )

    duration = old_end - old_start

    new_start = datetime.fromisoformat(new_start_time)
    new_end = new_start + duration

    validate_event_time(
        new_start.isoformat(),
        new_end.isoformat(),
        timezone
    )

    events = get_events(
        new_start.isoformat(),
        new_end.isoformat()
    )

    conflicts = [
        item for item in events
        if item["id"] != event_id
        and item.get("status") != "cancelled"
        and item.get("transparency") != "transparent"
    ]

    if conflicts:
        return {
            "success": False,
            "message": "Requested slot is busy",
            "alternative_slots": find_free_slots(
                new_start.astimezone(
                    ZoneInfo(timezone)
                ).date().isoformat(),
                int(duration.total_seconds() / 60),
                timezone
            )
        }

    service = get_calendar_client()

    updated_event = service.events().patch(
        calendarId=GOOGLE_CALENDAR_ID,
        eventId=event_id,
        body={
            "start": {
                "dateTime": new_start.isoformat(),
                "timeZone": timezone
            },
            "end": {
                "dateTime": new_end.isoformat(),
                "timeZone": timezone
            }
        }
    ).execute()

    return {
        "success": True,
        "message": "Event rescheduled successfully",
        "event_id": updated_event["id"],
        "title": updated_event.get("summary"),
        "start": updated_event["start"],
        "end": updated_event["end"]
    }

def delete_event(event_id: str) -> dict:

    if not event_id.strip():
        raise ValueError("Event ID is required")

    event = get_event(event_id)

    service = get_calendar_client()

    service.events().delete(
        calendarId=GOOGLE_CALENDAR_ID,
        eventId=event_id
    ).execute()

    return {
        "success": True,
        "message": "Event cancelled successfully",
        "event_id": event_id,
        "title": event.get("summary")
    }