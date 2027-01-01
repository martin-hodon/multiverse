// Reads ships' decks for decksurvey.js: { key, built: { groups, bounds }, at, over } -> { key, data }   (shipdecks.js survey)
import { survey } from "./shipdecks.js";

onmessage = ({ data: { key, built, at, over } }) => {
  const data = survey(built, { at, over });
  postMessage({ key, data }, [data.bins, data.first, data.y, data.deck, data.reached].map((a) => a.buffer));
};
