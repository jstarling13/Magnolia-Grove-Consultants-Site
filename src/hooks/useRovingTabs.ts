"use client";

import { useCallback, useRef, useState, type KeyboardEvent } from "react";

type Orientation = "horizontal" | "vertical" | "both";

/**
 * WAI-ARIA tabs with a roving tabindex: one tab in the Tab order, arrow keys
 * move between tabs (and select them), Home/End jump to the ends. Returns
 * prop getters so any markup can become an accessible tablist.
 */
export function useRovingTabs(
  count: number,
  idBase: string,
  orientation: Orientation = "horizontal"
) {
  const [active, setActive] = useState(0);
  const tabRefs = useRef<Array<HTMLButtonElement | null>>([]);

  const select = useCallback(
    (index: number, focus = false) => {
      const next = (index + count) % count;
      setActive(next);
      if (focus) tabRefs.current[next]?.focus();
    },
    [count]
  );

  const onKeyDown = useCallback(
    (event: KeyboardEvent<HTMLButtonElement>, index: number) => {
      const nextKeys =
        orientation === "horizontal"
          ? ["ArrowRight"]
          : orientation === "vertical"
            ? ["ArrowDown"]
            : ["ArrowRight", "ArrowDown"];
      const prevKeys =
        orientation === "horizontal"
          ? ["ArrowLeft"]
          : orientation === "vertical"
            ? ["ArrowUp"]
            : ["ArrowLeft", "ArrowUp"];

      let target: number | null = null;
      if (nextKeys.includes(event.key)) target = index + 1;
      else if (prevKeys.includes(event.key)) target = index - 1;
      else if (event.key === "Home") target = 0;
      else if (event.key === "End") target = count - 1;
      if (target === null) return;

      event.preventDefault();
      select(target, true);
    },
    [count, orientation, select]
  );

  const getTabProps = (index: number) => ({
    id: `${idBase}-tab-${index}`,
    role: "tab" as const,
    type: "button" as const,
    "aria-selected": index === active,
    "aria-controls": `${idBase}-panel-${index}`,
    tabIndex: index === active ? 0 : -1,
    onClick: () => select(index),
    onKeyDown: (event: KeyboardEvent<HTMLButtonElement>) => onKeyDown(event, index),
    ref: (node: HTMLButtonElement | null) => {
      tabRefs.current[index] = node;
    },
  });

  const getPanelProps = (index: number) => ({
    id: `${idBase}-panel-${index}`,
    role: "tabpanel" as const,
    "aria-labelledby": `${idBase}-tab-${index}`,
    hidden: index !== active,
    tabIndex: 0,
  });

  const tablistProps = {
    role: "tablist" as const,
    "aria-orientation":
      orientation === "vertical" ? ("vertical" as const) : ("horizontal" as const),
  };

  return { active, select, getTabProps, getPanelProps, tablistProps };
}
