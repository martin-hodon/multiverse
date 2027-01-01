# Mint Market (market.html)

A small browser game. The player builds and runs a supermarket. Everything is drawn with the flat 2-D
pictures of `assets2d/` (written as text: docs/pic2d.md). No 3-D and no libraries: one canvas and plain ES modules. Serve the folder over
HTTP (`python3 -m http.server 8471`) and open `market.html`.

## Play
- The lot is a grid. The shop floor is the lit area. The street is at the bottom; the yard and car park sit behind and beside the shop.
- Fixtures face south. Shoppers and staff use the tile in front of a fixture, which must stay free.
- The automatic doors stand on the front wall. People cross between the street and the shop only through doors.
- **Facings (planogram).** Self-service fixtures have facings, and every facing holds its own product:
  - shelves and chillers: 3 boards × 5 facings;
  - chest freezers: 8;
  - produce stands: 4 upper crates + 5 lower;
  - pick and mix: 3 bins;
  - egg stand: 1.
- Click a fixture to open its planogram:
  - click facings on its picture, or select a whole board or everything;
  - then click a product in the palette (by category);
  - the old goods go back to the stock room, and new products are ordered at once.
- New fixtures fill themselves in blocks: three plus two facings of a product per board.
- On the floor, every facing shows its own product. A facing running low is faded; an empty one shows a red price tag.
- **Stock pallets** are the stock room. Each holds 160 units.
- Deliveries come about an hour after ordering. The driver brings a roll cage to the nearest pallet.
- Ordering, from the Stock panel:
  - "Order for every shelf" orders once.
  - Automatic reordering runs at opening and at 14:00. With an **office clerk** at an office desk it runs every hour, and goods cost 5 % less.
- **Shelf stackers** carry boxes from the pallets to the emptiest shelf places, up to three places per run.
- **Counters** are staffed and put their goods in the basket:
  - bakery (baker);
  - meat and cheese (butcher);
  - fish (fishmonger).
- **Kiosks** are staffed, and shoppers pay at the kiosk:
  - news (kiosk vendor);
  - coffee (barista);
  - flowers (florist).
- Counters and kiosks make their own goods. They pay per sale and have a better margin.
- **Checkouts** need a cashier. **Self-checkouts** need nobody and are slower. A thief there pays half, unless a guard is near.
- **Shoppers**:
  - come in at a rate set by the reputation, the hour, the variety on offer, the size of the floor and the price level;
  - take a basket (9 items) or a trolley (18), or carry 4;
  - shop a list of 1–9 items, queue at counters and pay at the tills;
  - give up after waiting too long.
- A missed product costs mood. If an information desk is staffed, the shopper asks there and minds it less.
- Mood at the door moves the reputation (0–100, shown as stars).
- **Dirt** builds up where people walk. Litter bins halve it nearby. The odd jar breaks in an aisle.
- **Cleaners** mop the dirtiest tiles, with a wet-floor sign at spills. The night crew wipes 40 %.
- **The demolish tool** on bare floor at the shop's edge gives the tile back to the yard. Nothing may be cut off by it.
- **The bank closes the shop** at the end of a day with more than ¤3,000 of debt.
- **Construction workers** build chillers, freezers, counters, kiosks, checkouts, doors and **new floor**. Drag the floor tool next to the shop.
- Up to two builders work on a site. Large fixtures are taken down by builders; small ones go at once, with half the cost back.
- **Security guards** patrol and stop most shoplifters who pass near them.
- **Staff** tire through the day. They rest at **staff lockers**; without lockers they slow down.
- A **store manager** walks the floor. With an office desk in the shop, all staff are 15 % quicker.
- **Extras**: the bottle return, cash machine and vending machine bring a few more visitors and small fees.
- **Money**:
  - wages and running costs are paid each open hour (08:00–20:00);
  - building is paid when you place something;
  - goods are paid when ordered.
- An end-of-day report lists sales, costs, the result and the most missed products. The game saves to localStorage every evening.
- Goals with cash rewards are in the Goals panel.

## People
- People are drawn from walk sheets, `assets2d/people/walk/<name>.svg`.
- A sheet is 4 frames × 3 rows of 256 cells: the front, the back, and the side facing right (mirrored for left).
- The row follows the direction of travel and the frame the distance walked.
- People stand facing a shelf or counter while they use it or queue. Staff behind a counter face the front.
- Until a sheet exists, the person's front picture is drawn with a bob.

## Code
- `code/js/viewer/market/data.js` -- the catalogue:
  - products: picture id, category, price and cost;
  - fixtures: picture, footprint width, kind, slots, capacity, cost, build work and running cost;
  - staff roles: pictures, wage and posts;
  - goals.
- `code/js/viewer/market/world.js` -- the grid:
  - floor and outside, fixture occupancy, dirt and spills, building jobs;
  - walls with doors as the only crossings;
  - placement checks (the front tile free, no aisle cut off) and A* paths.
- `code/js/viewer/market/sim.js` -- `Game`:
  - the clock and money;
  - the behaviour of shoppers, staff and drivers (state machines with walk / wait / after-callbacks);
  - building, ordering, the end of the day and save/load.
- `code/js/viewer/market/draw.js` -- the canvas:
  - SVG pictures rasterised once per size bucket;
  - the floor, walls, windows and dirt;
  - fixtures and people sorted by their ground line;
  - goods drawn onto the fixture pictures at the fixture brief's coordinates (shelf boards at y 100/160/220 of the 256 box, freezer rim 176, crate lips 150/214);
  - the person behind a counter shows above its top, at y about 150.
- `code/js/viewer/market/main.js` -- the page:
  - the build palette, the panels (staff, stock, goals, report, help) and the inspector;
  - mouse and keys, the loop and saving;
  - `window.mintMarket` for tests.

## Pictures made for it (docs/pic2d.md)
- `assets2d/things/food/*.txt`, `things/objects/{shop,household}.txt` -- goods, 35 shop fixtures and props, drawn to the game's geometry (kind `fixture`).
- `assets2d/things/people/{staff,shoppers}.txt` -- 16 staff in the invented chain's teal/mint uniform and 12 shoppers, each said once;
  `things/people/walk.txt` -- their walk sheets, one line each (kind `walker` in `parts/folk.txt`).
- After a change: `node code/tools/pic2d.mjs build people/` (or `shop`, or nothing for all).
- The game also uses existing pictures: fruit, vegetables, the ATM, the vending machine, plants, cars and trees in the yard, tools for the palette, and others.
