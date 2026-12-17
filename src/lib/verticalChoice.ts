export const VERTICAL_STORAGE_KEY = "mg-vertical-choice";

export type Vertical = "political" | "business";

/* The choice lasts for one visit (sessionStorage), so a visitor is never
   locked to one side: the next visit asks again, and the header switch
   moves them either way at any time. Older builds kept it forever in
   localStorage; that copy is removed the first time we read. */
function store(): Storage | null {
  try {
    return window.sessionStorage;
  } catch {
    return null;
  }
}

export function readVertical(): Vertical | null {
  try {
    window.localStorage.removeItem(VERTICAL_STORAGE_KEY);
  } catch {
    // Storage disabled: nothing to clean up.
  }
  const v = store()?.getItem(VERTICAL_STORAGE_KEY);
  return v === "political" || v === "business" ? v : null;
}

export function saveVertical(value: Vertical) {
  try {
    store()?.setItem(VERTICAL_STORAGE_KEY, value);
  } catch {
    // Private browsing or storage disabled: the gate will just ask again.
  }
}
