import assert from "node:assert/strict";
import test from "node:test";
import {
  REFRESH_MS,
  automationRows,
  automationTag,
  belongsToSession,
  isVisibleAutomation,
  nextRunText,
  statusMarker,
} from "./automations.js";

const NOW = new Date(2026, 11, 17, 14, 0, 0, 0).getTime();
const SESSION_ID = "ses_current";

function automation(overrides = {}) {
  return {
    id: "aut_1",
    name: "Maple merge check",
    status: "active",
    trigger: { type: "cron", cron: "*/30 7-22 * * *" },
    nextDueAt: new Date(2026, 11, 17, 14, 30, 0, 0).getTime(),
    sessionID: "ses_creator",
    action: {
      type: "prompt",
      prompt: "merge check",
      to: { session: "ses_target" },
    },
    ...overrides,
  };
}

test("refresh interval matches the definition", () => {
  assert.equal(REFRESH_MS, 10_000);
});

test("visibility keeps active and paused future work only", () => {
  assert.equal(isVisibleAutomation(automation(), NOW), true);
  assert.equal(isVisibleAutomation(automation({ status: "paused" }), NOW), true);
  assert.equal(isVisibleAutomation(automation({ status: "done" }), NOW), false);
  assert.equal(
    isVisibleAutomation(automation({ expires: NOW - 1 }), NOW),
    false,
  );
  assert.equal(
    isVisibleAutomation(automation({ expires: NOW + 1 }), NOW),
    true,
  );
});

test("session tag matches creator or prompt target", () => {
  assert.equal(belongsToSession(automation({ sessionID: SESSION_ID }), SESSION_ID), true);
  assert.equal(
    belongsToSession(
      automation({ action: { type: "prompt", prompt: "x", to: { session: SESSION_ID } } }),
      SESSION_ID,
    ),
    true,
  );
  assert.equal(automationTag(automation(), SESSION_ID), "global");
  assert.equal(
    automationTag(automation({ sessionID: SESSION_ID }), SESSION_ID),
    "session",
  );
  assert.equal(
    automationTag(
      automation({ action: { type: "code", code: "return" } }),
      SESSION_ID,
    ),
    "global",
  );
  assert.equal(automationTag(automation(), undefined), "global");
});

test("status markers follow the agreed priority", () => {
  assert.deepEqual(statusMarker(automation()), { glyph: "●", tone: "green" });
  assert.deepEqual(statusMarker(automation({ running: true })), {
    glyph: "▶",
    tone: "green",
  });
  assert.deepEqual(statusMarker(automation({ lastOutcome: "failed" })), {
    glyph: "●",
    tone: "red",
  });
  assert.deepEqual(
    statusMarker(automation({ lastOutcome: "failed", running: true })),
    { glyph: "▶", tone: "green" },
  );
  assert.deepEqual(statusMarker(automation({ status: "paused" })), {
    glyph: "○",
    tone: "gray",
  });
  assert.deepEqual(
    statusMarker(automation({ status: "paused", lastOutcome: "failed" })),
    { glyph: "○", tone: "gray" },
  );
});

test("next run text uses local time and special cases", () => {
  assert.equal(nextRunText(automation(), NOW), "14:30");
  assert.equal(
    nextRunText(
      automation({ nextDueAt: new Date(2026, 11, 18, 7, 5, 0, 0).getTime() }),
      NOW,
    ),
    "Dec 18 07:05",
  );
  assert.equal(
    nextRunText(automation({ trigger: { type: "event", server: "mcp", event: "push" } }), NOW),
    "on event",
  );
  assert.equal(nextRunText(automation({ status: "paused" }), NOW), "");
  assert.equal(nextRunText(automation({ nextDueAt: undefined }), NOW), "");
});

test("rows filter, sort, normalize, and label automations", () => {
  const rows = automationRows(
    [
      automation({
        id: "aut_paused",
        name: "Paused watchdog",
        status: "paused",
        nextDueAt: NOW - 1000,
      }),
      automation({
        id: "aut_finished",
        name: "Finished one shot",
        status: "done",
        trigger: { type: "at", at: "past" },
      }),
      automation({
        id: "aut_later",
        name: "Later check",
        nextDueAt: new Date(2026, 11, 18, 7, 0, 0, 0).getTime(),
      }),
      automation({
        id: "aut_soon",
        name: "  Soon   check  ",
        sessionID: SESSION_ID,
      }),
      automation({
        id: "aut_expired",
        name: "Expired",
        expires: NOW - 1,
      }),
    ],
    SESSION_ID,
    NOW,
  );

  assert.deepEqual(
    rows.map((row) => [row.id, row.tag, row.timeText, row.name]),
    [
      ["aut_soon", "session", "14:30", "Soon check"],
      ["aut_later", "global", "Dec 18 07:00", "Later check"],
      ["aut_paused", "global", "", "Paused watchdog"],
    ],
  );
  assert.equal(rows[0].glyph, "●");
  assert.equal(rows[0].tone, "green");
  assert.equal(rows[2].glyph, "○");
  assert.equal(rows[2].tone, "gray");
});

test("an unnamed automation gets a fallback label", () => {
  const [row] = automationRows([automation({ name: "   " })], SESSION_ID, NOW);
  assert.equal(row.name, "Untitled automation");
});
