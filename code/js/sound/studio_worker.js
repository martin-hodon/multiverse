// THE STUDIO'S OWN ROOM (studio.js): what is said, called and played, worked out as samples off the frame's thread.
import { renderText, renderVocal } from "./speech.js";
import { renderCall } from "./calls.js";
import { renderNote, levelOf } from "./instruments.js";

const MAKE = { text: renderText, vocal: renderVocal, call: renderCall, note: renderNote, level: levelOf };

self.onmessage = ({ data: { id, kind, args } }) => {
  try { const out = MAKE[kind](...args); self.postMessage({ id, out }, out?.buffer ? [out.buffer] : []); }
  catch (e) { self.postMessage({ id, error: String(e) }); }
};
