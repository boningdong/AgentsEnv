/** @jsxImportSource @opentui/solid */
import { Plugin, usePlugin } from "@opencode/plugin/tui";
import {
  For,
  Show,
  createEffect,
  createMemo,
  createSignal,
  onCleanup,
} from "solid-js";
import { REFRESH_MS, automationRows } from "./automations.js";

function Automations(props) {
  const context = usePlugin();
  const [automations, setAutomations] = createSignal([]);
  const [status, setStatus] = createSignal("loading");
  const [view, updateView] = context.storage.store(
    "automations-sidebar-view",
    { initial: { open: true } },
  );

  const directory = createMemo(() => {
    const session = context.data.session.get(props.sessionID);
    return (
      session?.location?.directory ??
      context.location?.directory ??
      context.data.location.default().directory
    );
  });

  const rows = createMemo(() =>
    automationRows(automations(), props.sessionID),
  );

  const markerColor = (tone) => {
    if (tone === "green") {
      return context.theme.text.feedback.success.base;
    }
    if (tone === "red") {
      return context.theme.text.feedback.error.base;
    }
    return context.theme.text.muted;
  };

  createEffect(() => {
    const currentDirectory = directory();
    if (!currentDirectory) {
      return;
    }

    const abort = new AbortController();
    let isActive = true;
    let inFlight = false;

    setStatus("loading");
    setAutomations([]);

    const refresh = async () => {
      if (!isActive || inFlight) {
        return;
      }
      inFlight = true;
      try {
        const list =
          await context.client.experimental.automation.list(
            { directory: currentDirectory },
            {
              signal: AbortSignal.any([
                abort.signal,
                AbortSignal.timeout(REFRESH_MS),
              ]),
            },
          );
        if (!isActive) {
          return;
        }
        setAutomations(list);
        setStatus("ready");
      } catch {
        if (!isActive) {
          return;
        }
        setStatus((previous) =>
          previous === "ready" ? previous : "unavailable",
        );
      } finally {
        inFlight = false;
      }
    };

    void refresh();
    const timer = setInterval(refresh, REFRESH_MS);

    onCleanup(() => {
      isActive = false;
      clearInterval(timer);
      abort.abort();
    });
  });

  return (
    <box flexDirection="column" flexShrink={0} gap={0}>
      <box
        flexDirection="row"
        gap={1}
        onMouseDown={() => {
          updateView((draft) => {
            draft.open = !draft.open;
          }).catch((error) => {
            console.error(
              "Failed to persist automations sidebar state",
              error,
            );
          });
        }}
      >
        <text fg={context.theme.text.base} selectable={false}>
          {view.open ? "▼" : "▶"}
        </text>
        <text fg={context.theme.text.base} selectable={false}>
          <b>Automations</b>
        </text>
      </box>
      <Show when={view.open}>
        <Show
          when={status() === "ready"}
          fallback={
            <text
              fg={context.theme.text.muted}
              selectable={false}
              wrapMode="none"
              truncate={true}
            >
              {status() === "loading" ? "Loading…" : "Unavailable"}
            </text>
          }
        >
          <Show
            when={rows().length > 0}
            fallback={
              <text
                fg={context.theme.text.muted}
                selectable={false}
                wrapMode="none"
                truncate={true}
              >
                No automations
              </text>
            }
          >
            <For each={rows()}>
              {(row) => (
                <box
                  flexDirection="row"
                  flexShrink={0}
                  gap={1}
                  minWidth={0}
                >
                  <text
                    fg={markerColor(row.tone)}
                    selectable={false}
                    wrapMode="none"
                    flexShrink={0}
                  >
                    {row.glyph}
                  </text>
                  <text
                    fg={context.theme.text.base}
                    selectable={false}
                    wrapMode="none"
                    truncate={true}
                    flexGrow={1}
                    flexShrink={1}
                    minWidth={0}
                  >
                    <b>{row.name}</b>
                  </text>
                  <text
                    fg={context.theme.text.muted}
                    selectable={false}
                    wrapMode="none"
                    flexShrink={0}
                  >
                    {`· ${[row.timeText, row.tag].filter(Boolean).join(" · ")}`}
                  </text>
                </box>
              )}
            </For>
          </Show>
        </Show>
      </Show>
    </box>
  );
}

export default Plugin.define({
  id: "automations.sidebar",
  setup(context) {
    return context.ui.slot({
      append: "sidebar.content",
      render: (props) => <Automations sessionID={props.sessionID} />,
    });
  },
});
