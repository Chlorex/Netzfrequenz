"""Small asynchronous client for the public XML feed."""

import math
from dataclasses import dataclass
from datetime import datetime, timedelta
from xml.etree import ElementTree

import aiohttp

from .const import URL


class InvalidData(ValueError):
    """The provider returned invalid or outdated data."""


@dataclass(frozen=True)
class Measurement:
    """One measurement from the provider."""

    frequency: float
    timestamp: datetime


def parse_measurement(xml: str, now: datetime, interval: int) -> Measurement:
    """Parse and validate a bounded XML response."""
    try:
        if "<!" in xml:
            raise ValueError("XML declarations other than the prolog are unsupported")
        root = ElementTree.fromstring(xml)
        if root.tag != "r":
            raise ValueError("Unexpected XML root")
        frequency = float(root.findtext("f", ""))
        timestamp = datetime.fromisoformat(root.findtext("z", ""))
        if not math.isfinite(frequency) or frequency <= 0:
            raise ValueError("Invalid frequency")
        if timestamp.utcoffset() is None:
            raise ValueError("Missing timezone")
        age = now - timestamp
        if age > timedelta(seconds=max(30, 2 * interval)):
            raise ValueError("Outdated measurement")
        if age < -timedelta(seconds=30):
            raise ValueError("Measurement timestamp is in the future")
    except (ValueError, ElementTree.ParseError, OverflowError) as err:
        raise InvalidData(str(err)) from err
    return Measurement(frequency, timestamp)


async def fetch_measurement(
    session: aiohttp.ClientSession, now: datetime, interval: int
) -> Measurement:
    """Fetch a single measurement with TLS verification and a response size limit."""
    async with session.get(URL, timeout=aiohttp.ClientTimeout(total=10)) as response:
        response.raise_for_status()
        payload = bytearray()
        async for chunk in response.content.iter_chunked(1024):
            payload.extend(chunk)
            if len(payload) > 16384:
                raise InvalidData("Response exceeds 16 KiB")
        try:
            xml = payload.decode("utf-8-sig")
        except UnicodeDecodeError as err:
            raise InvalidData("Response is not UTF-8") from err
        return parse_measurement(xml, now, interval)
