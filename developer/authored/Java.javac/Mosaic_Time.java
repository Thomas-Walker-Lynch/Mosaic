package com.ReasoningTechnology.Mosaic;

import java.time.Instant;
import java.time.ZoneOffset;
import java.time.format.DateTimeFormatter;

public class Mosaic_Time{

  private static final DateTimeFormatter FORMAT =
    DateTimeFormatter.ofPattern("yyyy-MM-dd'T'HH:mm:ss.SSS'Z'").withZone(ZoneOffset.UTC);

  // The current time, UTC, in ISO 8601 to the millisecond, as in
  // 2026-12-01T06:24:00.123Z. The Python Mosaic writes the same form.
  public static String iso_UTC_time(){
    return FORMAT.format(Instant.now());
  }

}
