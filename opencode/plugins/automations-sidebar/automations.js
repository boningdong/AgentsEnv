export const REFRESH_MS = 10_000;

const MONTHS = [
  "Jan",
  "Feb",
  "Mar",
  "Apr",
  "May",
  "Jun",
  "Jul",
  "Aug",
  "Sep",
  "Oct",
  "Nov",
  "Dec",
];

function isTimestamp(value) {
  return typeof value === "number" && Number.isFinite(value);
}

function cleanName(automation) {
  return automation.name.replace(/\s+/g, " ").trim() || "Untitled automation";
}

function isSameLocalDay(left, right) {
  return (
    left.getFullYear() === right.getFullYear() &&
    left.getMonth() === right.getMonth() &&
    left.getDate() === right.getDate()
  );
}

function clockTime(date) {
  const hours = String(date.getHours()).padStart(2, "0");
  const minutes = String(date.getMinutes()).padStart(2, "0");
  return `${hours}:${minutes}`;
}

export function isVisibleAutomation(automation, now = Date.now()) {
  if (automation.status !== "active" && automation.status !== "paused") {
    return false;
  }
  if (isTimestamp(automation.expires) && automation.expires <= now) {
    return false;
  }
  return true;
}

export function belongsToSession(automation, sessionID) {
  if (!sessionID) {
    return false;
  }
  if (automation.sessionID === sessionID) {
    return true;
  }
  return (
    automation.action?.type === "prompt" &&
    automation.action.to?.session === sessionID
  );
}

export function automationTag(automation, sessionID) {
  return belongsToSession(automation, sessionID) ? "session" : "global";
}

export function statusMarker(automation) {
  if (automation.status === "paused") {
    return { glyph: "○", tone: "gray" };
  }
  if (automation.running === true) {
    return { glyph: "▶", tone: "green" };
  }
  if (automation.lastOutcome === "failed") {
    return { glyph: "●", tone: "red" };
  }
  return { glyph: "●", tone: "green" };
}

export function nextRunText(automation, now = Date.now()) {
  if (automation.status !== "active") {
    return "";
  }
  if (automation.trigger?.type === "event") {
    return "on event";
  }
  if (!isTimestamp(automation.nextDueAt)) {
    return "";
  }
  const due = new Date(automation.nextDueAt);
  const current = new Date(now);
  if (isSameLocalDay(due, current)) {
    return clockTime(due);
  }
  return `${MONTHS[due.getMonth()]} ${due.getDate()} ${clockTime(due)}`;
}

export function automationRow(automation, sessionID, now = Date.now()) {
  const marker = statusMarker(automation);
  return {
    id: automation.id,
    name: cleanName(automation),
    glyph: marker.glyph,
    tone: marker.tone,
    timeText: nextRunText(automation, now),
    tag: automationTag(automation, sessionID),
  };
}

function statusRank(automation) {
  return automation.status === "active" ? 0 : 1;
}

function dueRank(automation) {
  return isTimestamp(automation.nextDueAt)
    ? automation.nextDueAt
    : Number.POSITIVE_INFINITY;
}

export function automationRows(automations, sessionID, now = Date.now()) {
  return automations
    .filter((automation) => isVisibleAutomation(automation, now))
    .toSorted(
      (left, right) =>
        statusRank(left) - statusRank(right) ||
        dueRank(left) - dueRank(right) ||
        cleanName(left).localeCompare(cleanName(right)) ||
        left.id.localeCompare(right.id),
    )
    .map((automation) => automationRow(automation, sessionID, now));
}
