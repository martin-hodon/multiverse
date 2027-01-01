// MINT MARKET -- the catalogue: products, fixtures, staff roles. Pictures are ids in assets2d/ (code/tools/svg2d).
// Prices are in an invented currency shown as "¤"; cost = what the shop pays the wholesaler.

export const TILE = 64;
export const PIC = (id) => `../../assets2d/${id}.svg`;

// Categories: where a product is sold (`at` = fixture kinds) and how often shoppers want it (`w`).
// Counter items (bakery/meat/fish/cheese) go into the basket and are paid at the checkout; kiosk items
// (news/coffee/flowers) are paid at the kiosk.
export const CATS = {
  produce:   { name: "Fruit & veg", w: 18, icon: "food/fruit/apple" },
  groceries: { name: "Groceries", w: 18, icon: "food/groceries/pasta" },
  drinks:    { name: "Drinks", w: 13, icon: "food/drinks/water-bottle" },
  dairy:     { name: "Dairy", w: 12, icon: "food/dairy-eggs/milk-carton" },
  bakery:    { name: "Bakery", w: 10, icon: "food/bakery/bread-loaf" },
  meat:      { name: "Meat counter", w: 6, icon: "food/meat-fish/steak" },
  meatpack:  { name: "Packed meat", w: 5, icon: "food/meat-fish/minced-meat" },
  fish:      { name: "Fish", w: 4, icon: "food/meat-fish/whole-fish-ice" },
  cheese:    { name: "Cheese counter", w: 3, icon: "food/dairy-eggs/cheese-wheel" },
  eggs:      { name: "Eggs", w: 6, icon: "food/dairy-eggs/egg-box" },
  frozen:    { name: "Frozen", w: 5, icon: "food/groceries/frozen-pizza" },
  sweets:    { name: "Sweets", w: 8, icon: "food/sweets/chocolate-bar" },
  loose:     { name: "Pick & mix", w: 2, icon: "food/sweets/gummy-bears" },
  household: { name: "Household", w: 8, icon: "food/groceries/washing-powder" },
  news:      { name: "Papers", w: 3, icon: "objects/writing-books/newspaper" },
  coffee:    { name: "Coffee", w: 4, icon: "food/drinks/coffee-to-go" },
  flowers:   { name: "Flowers", w: 2, icon: "plants/flowers/tulip" },
};

const P = [];
// counters and kiosks prepare their goods themselves: a better margin
const MADE = new Set(["bakery", "meat", "fish", "cheese", "coffee", "flowers"]);
function add(cat, list) {
  for (const [pic, name, price] of list) {
    const id = pic.split("/").pop();
    P.push({ id, name, cat, pic, price, cost: +(price * (MADE.has(cat) ? 0.4 : 0.52)).toFixed(2) });
  }
}
add("produce", [
  ["food/fruit/apple", "Apples", 0.9], ["food/fruit/banana", "Bananas", 0.8], ["food/fruit/orange", "Oranges", 1.0],
  ["food/fruit/pear", "Pears", 1.0], ["food/fruit/grapes", "Grapes", 2.2], ["food/fruit/strawberries", "Strawberries", 2.5],
  ["food/fruit/lemon", "Lemons", 0.6], ["food/fruit/watermelon", "Watermelon", 3.5], ["food/vegetables/tomato", "Tomatoes", 1.4],
  ["food/vegetables/carrot", "Carrots", 0.7], ["food/vegetables/potatoes", "Potatoes", 1.6], ["food/vegetables/lettuce", "Lettuce", 1.0],
  ["food/vegetables/cucumber", "Cucumber", 0.6], ["food/vegetables/onion", "Onions", 0.8], ["food/vegetables/broccoli", "Broccoli", 1.3],
  ["food/vegetables/bell-pepper", "Peppers", 1.2], ["food/vegetables/cabbage", "Cabbage", 1.1], ["food/fruit/avocado", "Avocado", 1.3],
]);
add("groceries", [
  ["food/groceries/cereal-box", "Cereal", 2.8], ["food/groceries/pasta", "Pasta", 1.2], ["food/groceries/rice-bag", "Rice", 1.8],
  ["food/groceries/flour-bag", "Flour", 0.9], ["food/groceries/sugar-pack", "Sugar", 1.1], ["food/groceries/coffee-pack", "Coffee beans", 5.5],
  ["food/groceries/tea-box", "Tea", 2.2], ["food/groceries/tinned-tomatoes", "Tinned tomatoes", 0.8], ["food/groceries/tinned-fish", "Sardines", 1.5],
  ["food/groceries/jam-jar", "Jam", 2.0], ["food/groceries/honey-jar", "Honey", 4.5], ["food/groceries/olive-oil", "Olive oil", 6.5],
  ["food/groceries/ketchup", "Ketchup", 1.9], ["food/groceries/spice-jars", "Spices", 2.4], ["food/groceries/breakfast-muesli", "Muesli", 3.2],
  ["food/groceries/noodles", "Cup noodles", 1.1], ["food/groceries/salt-pack", "Salt", 0.6], ["food/bakery/sliced-bread", "Sliced bread", 1.6],
  ["food/groceries/crisps", "Crisps", 1.7],
]);
add("drinks", [
  ["food/drinks/water-bottle", "Water", 0.5], ["food/drinks/water-six-pack", "Water 6-pack", 2.8], ["food/drinks/juice-carton", "Orange juice", 1.9],
  ["food/drinks/soda-can", "Soda", 0.9], ["food/drinks/soda-bottle", "Lemonade", 1.4], ["food/drinks/cola-bottle", "Cola", 1.5],
  ["food/drinks/energy-drink", "Energy drink", 1.6], ["food/drinks/beer-bottle", "Beer", 1.1], ["food/drinks/beer-crate", "Beer crate", 16],
  ["food/drinks/red-wine", "Red wine", 7.5], ["food/drinks/sparkling-wine", "Sparkling wine", 11],
]);
add("dairy", [
  ["food/dairy-eggs/milk-carton", "Milk", 1.1], ["food/dairy-eggs/milk-bottle", "Milk in glass", 1.6], ["food/dairy-eggs/yoghurt", "Yoghurt", 0.7],
  ["food/dairy-eggs/butter", "Butter", 2.3], ["food/dairy-eggs/cream-pot", "Cream", 1.2], ["food/dairy-eggs/cheese-wedge", "Cheese", 2.9],
]);
add("eggs", [["food/dairy-eggs/egg-box", "Eggs (6)", 2.1], ["food/dairy-eggs/eggs", "Loose eggs", 0.4]]);
add("bakery", [
  ["food/bakery/bread-loaf", "Farmhouse loaf", 3.2], ["food/bakery/rye-bread", "Rye bread", 3.4], ["food/bakery/baguette", "Baguette", 1.5],
  ["food/bakery/bread-rolls", "Rolls", 1.2], ["food/bakery/pretzel", "Pretzel", 0.9], ["food/bakery/croissant", "Croissant", 1.3],
  ["food/bakery/doughnut", "Doughnut", 1.4], ["food/bakery/muffin", "Muffin", 1.8], ["food/bakery/layer-cake", "Cake", 14],
  ["food/bakery/fruit-tart", "Fruit tart", 3.5], ["food/bakery/apple-pie", "Apple pie", 9], ["food/bakery/cinnamon-bun", "Cinnamon bun", 1.9],
  ["food/bakery/flatbread", "Flatbread", 1.4],
]);
add("meat", [
  ["food/meat-fish/steak", "Steak", 8.5], ["food/meat-fish/pork-chop", "Pork chops", 5.5], ["food/meat-fish/salami", "Salami", 3.8],
  ["food/meat-fish/ham", "Ham", 4.2], ["food/meat-fish/roast-chicken", "Roast chicken", 7.5], ["food/meat-fish/chicken-drumstick", "Drumsticks", 4],
]);
add("meatpack", [
  ["food/meat-fish/minced-meat", "Mince", 4.5], ["food/meat-fish/sausages", "Sausages", 3.5], ["food/meat-fish/bacon", "Bacon", 2.9],
  ["food/meat-fish/raw-chicken", "Whole chicken", 6.5],
]);
add("fish", [
  ["food/meat-fish/whole-fish-ice", "Fresh fish", 9], ["food/meat-fish/fish-fillet", "Salmon fillet", 7], ["food/meat-fish/prawns", "Prawns", 6.5],
  ["food/meat-fish/mussels", "Mussels", 5], ["food/meat-fish/smoked-fish", "Smoked fish", 4.5],
]);
add("cheese", [["food/dairy-eggs/cheese-wheel", "Cheese from the wheel", 4.8], ["food/dairy-eggs/butter", "Farm butter", 3.1]]);
P.find((p) => p.cat === "cheese" && p.id === "butter").id = "farm-butter";
add("frozen", [
  ["food/groceries/frozen-pizza", "Frozen pizza", 3.2], ["food/groceries/frozen-peas", "Frozen peas", 1.6], ["food/sweets/ice-cream-tub", "Ice cream", 3.9],
]);
add("sweets", [
  ["food/sweets/chocolate-bar", "Chocolate", 1.2], ["food/sweets/lollipop", "Lollipop", 0.5], ["food/sweets/cookies", "Cookies", 1.9],
  ["food/sweets/box-of-chocolates", "Pralines", 8], ["food/sweets/candy-cane", "Candy cane", 0.7], ["food/sweets/marzipan", "Marzipan", 3.5],
]);
add("loose", [["food/sweets/wrapped-sweets", "Bonbons", 1.5], ["food/sweets/gummy-bears", "Gummy bears", 1.5], ["food/sweets/liquorice", "Liquorice", 1.5]]);
add("household", [
  ["food/groceries/washing-powder", "Washing powder", 6], ["food/groceries/dish-soap", "Washing-up liquid", 1.5], ["food/groceries/kitchen-roll", "Kitchen roll", 2.4],
  ["food/groceries/shampoo", "Shampoo", 2.9], ["food/groceries/nappies", "Nappies", 9], ["food/groceries/pet-food", "Pet food", 3.5],
  ["objects/household/toilet-roll", "Toilet roll", 3.2], ["objects/household/soap", "Soap", 1.2], ["objects/household/toothpaste", "Toothpaste", 1.6],
  ["objects/household/sponge", "Sponges", 1.1],
]);
add("news", [["objects/writing-books/newspaper", "Newspaper", 1.8], ["objects/writing-books/magazine", "Magazine", 3.9], ["objects/writing-books/comic", "Comic", 2.9], ["objects/money-trade/ticket", "Lottery ticket", 2]]);
add("coffee", [["food/drinks/coffee-to-go", "Coffee to go", 2.6], ["food/drinks/tea-cup", "Tea", 2], ["food/sweets/cupcake", "Cupcake", 2.4], ["food/sweets/ice-cream-cone", "Ice cream cone", 2.2]]);
add("flowers", [["plants/flowers/tulip", "Tulips", 6], ["plants/flowers/rose", "Roses", 9], ["plants/flowers/sunflower", "Sunflowers", 7], ["plants/flowers/chrysanthemum", "Chrysanthemums", 6.5]]);

export const PRODUCTS = P;
export const PROD = Object.fromEntries(P.map((p) => [p.id, p]));

// Fixture kinds:
//  stock    -- self-service: FACINGS (layout below), each holding its own product (cap units each), refilled by
//              shelf stackers from the stock room
//  counter  -- staffed service counter (item into the basket), kiosk -- staffed, pays on the spot
//  checkout / selfcheck -- pay; info / office / staff / store / carts / door / decor / extra -- see sim.js
// layout: how goods are drawn on the sprite (board heights in the 256 box, from the fixture brief)
//  w: footprint width in tiles (depth is always 1 tile; customers use the tile in front = south),
//  build: construction work in worker-minutes (0 = placed at once), cost, run = running cost per open hour
// The facings of the self-service fixtures, in the picture's 256 box (from the fixture brief): x = centre, y = the
// line the goods stand on, s = drawn size, b = board/row (for "select the board"), g = group for the default fill.
const row = (n, x0, dx, y, s, b, groups) => Array.from({ length: n }, (_, j) => ({ x: x0 + j * dx, y, s, b, g: groups[j] }));
export const FACINGS = {
  boards: [0, 1, 2].flatMap((b) => row(5, 46, 41, [100, 160, 220][b] - 1, 48, b, [b * 2, b * 2, b * 2, b * 2 + 1, b * 2 + 1])),
  heap: row(8, 37, 26, 180, 44, 0, [0, 0, 0, 0, 1, 1, 1, 1]),
  crates: [...row(4, 62, 44, 150, 50, 0, [0, 0, 1, 1]), ...row(5, 38, 45, 214, 52, 1, [2, 2, 2, 3, 3])],
  egg: [{ x: 128, y: 200, s: 0, b: 0, g: 0 }],
  bins: row(3, 70, 58, 180, 0, 0, [0, 1, 2]),
};
export const FIXTURES = {
  shelf:     { name: "Shelf", pic: "objects/shop/shop-shelf", w: 2, kind: "stock", cats: ["groceries", "drinks", "sweets", "household"], cap: 6, cost: 450, build: 0, run: 0.2, layout: "boards", group: "Shelves" },
  chiller:   { name: "Chiller", pic: "objects/shop/multideck-chiller", w: 2, kind: "stock", cats: ["dairy", "meatpack", "drinks", "eggs"], cap: 7, cost: 2600, build: 40, run: 1.4, layout: "boards", group: "Shelves" },
  freezer:   { name: "Chest freezer", pic: "objects/shop/chest-freezer", w: 2, kind: "stock", cats: ["frozen"], cap: 6, cost: 2100, build: 30, run: 1.2, layout: "heap", group: "Shelves" },
  produce:   { name: "Produce stand", pic: "objects/shop/produce-stand", w: 2, kind: "stock", cats: ["produce"], cap: 6, cost: 650, build: 0, run: 0, layout: "crates", group: "Shelves" },
  eggstand:  { name: "Egg stand", pic: "objects/shop/egg-stand", w: 1, kind: "stock", cats: ["eggs"], cap: 24, cost: 250, build: 0, run: 0, layout: "egg", group: "Shelves" },
  pickmix:   { name: "Pick and mix", pic: "objects/shop/pick-and-mix", w: 2, kind: "stock", cats: ["loose"], cap: 18, cost: 1300, build: 15, run: 0.1, layout: "bins", group: "Shelves" },
  pallet:    { name: "Stock pallet", pic: "objects/shop/stock-pallet", w: 1, kind: "store", cost: 300, build: 0, run: 0, room: 160, group: "Shelves", note: "stock room space: deliveries go here, stackers fetch from here" },
  bakery:    { name: "Bakery counter", pic: "objects/shop/bakery-counter", w: 2, kind: "counter", cats: ["bakery"], role: "baker", cost: 5200, build: 60, run: 2.5, group: "Counters" },
  deli:      { name: "Meat counter", pic: "objects/shop/deli-counter", w: 2, kind: "counter", cats: ["meat"], role: "butcher", cost: 5000, build: 60, run: 2.2, group: "Counters" },
  fishc:     { name: "Fish counter", pic: "objects/shop/fish-counter", w: 2, kind: "counter", cats: ["fish"], role: "fishmonger", cost: 5400, build: 60, run: 2.4, group: "Counters" },
  cheesec:   { name: "Cheese counter", pic: "objects/shop/cheese-counter", w: 2, kind: "counter", cats: ["cheese"], role: "butcher", cost: 3600, build: 45, run: 1.2, group: "Counters" },
  news:      { name: "News kiosk", pic: "objects/shop/news-kiosk", w: 2, kind: "kiosk", cats: ["news"], role: "vendor", cost: 2200, build: 40, run: 0.3, group: "Kiosks" },
  coffee:    { name: "Coffee kiosk", pic: "objects/shop/coffee-kiosk", w: 2, kind: "kiosk", cats: ["coffee"], role: "barista", cost: 3400, build: 45, run: 0.9, group: "Kiosks" },
  flowerk:   { name: "Flower kiosk", pic: "objects/shop/flower-kiosk", w: 2, kind: "kiosk", cats: ["flowers"], role: "florist", cost: 1900, build: 35, run: 0.2, group: "Kiosks" },
  checkout:  { name: "Checkout", pic: "objects/shop/checkout-counter", w: 2, kind: "checkout", role: "cashier", cost: 1900, build: 30, run: 0.4, group: "Checkout" },
  selfcheck: { name: "Self-checkout", pic: "objects/shop/self-checkout", w: 1, kind: "selfcheck", cost: 3200, build: 30, run: 0.5, group: "Checkout", note: "no cashier, slower; some shoppers 'forget' items unless a guard is about" },
  baskets:   { name: "Basket stack", pic: "objects/shop/basket-stack", w: 1, kind: "carts", carry: 9, cost: 150, build: 0, run: 0, group: "Checkout", note: "shoppers take a basket: 9 items instead of 4" },
  trolleys:  { name: "Trolley bay", pic: "objects/shop/trolley-bay", w: 2, kind: "carts", carry: 18, cost: 900, build: 0, run: 0, group: "Checkout", note: "trolleys: 18 items, bigger shops sell more" },
  info:      { name: "Information desk", pic: "objects/shop/info-desk", w: 2, kind: "info", role: "info", cost: 1600, build: 30, run: 0.2, group: "Service", note: "shoppers who can't find something ask here and mind it less; the clerk notes what is missing" },
  office:    { name: "Office desk", pic: "objects/shop/office-desk", w: 2, kind: "office", role: "office", cost: 2000, build: 30, run: 0.3, group: "Service", note: "an office clerk at the desk reorders every hour by what sells, 10 % cheaper; with a desk, a store manager makes all staff quicker" },
  lockers:   { name: "Staff lockers", pic: "objects/shop/staff-lockers", w: 1, kind: "staff", cost: 600, build: 15, run: 0, group: "Service", note: "staff rest here: tired staff without lockers work slower" },
  bottles:   { name: "Bottle return", pic: "objects/shop/bottle-return", w: 1, kind: "extra", cost: 2600, build: 25, run: 0.3, group: "Service", note: "shoppers bring empties: more visits, happier" },
  atm:       { name: "Cash machine", pic: "objects/electronics/atm", w: 1, kind: "extra", cost: 3000, build: 20, run: 0.2, group: "Service", note: "a small fee per use; shoppers like it" },
  vending:   { name: "Vending machine", pic: "objects/electronics/vending-machine", w: 1, kind: "extra", cost: 1400, build: 10, run: 0.3, group: "Service", note: "sells snacks on its own" },
  door:      { name: "Automatic doors", pic: "objects/shop/sliding-doors", w: 2, kind: "door", cost: 1200, build: 40, run: 0.2, group: "Building", note: "must stand on the front wall (street side)" },
  plant1:    { name: "Monstera", pic: "plants/flowers/monstera", w: 1, kind: "decor", cost: 90, build: 0, run: 0, group: "Decor" },
  plant2:    { name: "Rubber plant", pic: "plants/flowers/rubberplant", w: 1, kind: "decor", cost: 90, build: 0, run: 0, group: "Decor" },
  plant3:    { name: "Peace lily", pic: "plants/flowers/spathiphyllum", w: 1, kind: "decor", cost: 70, build: 0, run: 0, group: "Decor" },
  bench:     { name: "Bench", pic: "objects/street/bench-park", w: 2, kind: "decor", cost: 220, build: 0, run: 0, group: "Decor" },
  bin:       { name: "Litter bin", pic: "objects/street/litter-bin", w: 1, kind: "decor", cost: 60, build: 0, run: 0, group: "Decor", note: "less litter around it" },
};
for (const [k, f] of Object.entries(FIXTURES)) f.key = k;

// Staff: wage per open hour; `post` = fixture kinds the role stands at.
export const ROLES = {
  cashier:  { name: "Cashier", pics: ["people/staff/cashier"], wage: 5, post: ["checkout"], about: "staffs a checkout" },
  stacker:  { name: "Shelf stacker", pics: ["people/staff/shelf-stacker"], wage: 4.5, about: "refills shelves from the stock pallets" },
  cleaner:  { name: "Cleaner", pics: ["people/staff/cleaner"], wage: 4, about: "mops dirt and spills" },
  builder:  { name: "Construction worker", pics: ["people/staff/construction-worker", "people/staff/electrician"], wage: 7.5, about: "builds counters, kiosks, chillers, doors and new floor" },
  baker:    { name: "Baker", pics: ["people/staff/baker"], wage: 6, post: ["bakery"], about: "serves at the bakery counter" },
  butcher:  { name: "Butcher", pics: ["people/staff/butcher"], wage: 6, post: ["deli", "cheesec"], about: "serves at the meat or cheese counter" },
  fishmonger: { name: "Fishmonger", pics: ["people/staff/fishmonger"], wage: 6, post: ["fishc"], about: "serves at the fish counter" },
  vendor:   { name: "Kiosk vendor", pics: ["people/staff/kiosk-vendor"], wage: 4.5, post: ["news"], about: "runs the news kiosk" },
  barista:  { name: "Barista", pics: ["people/staff/barista"], wage: 5, post: ["coffee"], about: "runs the coffee kiosk" },
  florist:  { name: "Florist", pics: ["people/staff/florist"], wage: 5, post: ["flowerk"], about: "runs the flower kiosk" },
  info:     { name: "Information clerk", pics: ["people/staff/info-clerk"], wage: 5, post: ["info"], about: "helps shoppers at the information desk" },
  office:   { name: "Office clerk", pics: ["people/staff/office-clerk"], wage: 6, post: ["office"], about: "at an office desk: orders stock automatically" },
  manager:  { name: "Store manager", pics: ["people/staff/store-manager"], wage: 11, about: "walks the floor; with an office desk in the shop all staff work 15 % quicker" },
  guard:    { name: "Security guard", pics: ["people/staff/security-guard"], wage: 5.5, about: "walks the floor and stops shoplifters" },
};

export const SHOPPER_PICS = [
  "people/shoppers/shopper-woman", "people/shoppers/shopper-man", "people/shoppers/shopper-elderly-woman", "people/shoppers/shopper-elderly-man",
  "people/shoppers/shopper-child", "people/shoppers/shopper-teen", "people/shoppers/shopper-parent", "people/shoppers/shopper-student",
  "people/shoppers/shopper-business", "people/shoppers/shopper-wheelchair", "people/shoppers/shopper-headscarf", "people/shoppers/shopper-sporty",
];
export const DRIVER_PIC = "people/staff/delivery-driver";

export const GOALS = [
  { id: "first", text: "Serve your first 10 shoppers", test: (g) => g.stats.servedTotal >= 10, reward: 500 },
  { id: "bakery", text: "Open a bakery counter with a baker", test: (g) => g.staffedKind("bakery"), reward: 1500 },
  { id: "day300", text: "Serve 300 shoppers in one day", test: (g) => g.stats.day.served >= 300, reward: 2000 },
  { id: "fresh", text: "Run a meat and a fish counter", test: (g) => g.staffedKind("deli") && g.staffedKind("fishc"), reward: 3000 },
  { id: "kiosks", text: "Have two different kiosks", test: (g) => ["news", "coffee", "flowerk"].filter((k) => g.has(k)).length >= 2, reward: 2500 },
  { id: "office", text: "Put an office clerk at an office desk", test: (g) => g.staffedKind("office", "office"), reward: 1000 },
  { id: "big", text: "Grow the shop floor to 300 tiles", test: (g) => g.world.floorCount() >= 300, reward: 4000 },
  { id: "stars4", text: "End a day with 4 stars", test: (g) => (g.repDay || 0) >= 70, reward: 5000 },
  { id: "clean", text: "End a day with no shoplifting and a guard on the floor", test: (g) => g.t > 19.9 * 60 && g.stats.day.stolen === 0 && (g.staffCount.guard || 0) > 0, reward: 1500 },
  { id: "day600", text: "Serve 600 shoppers in one day", test: (g) => g.stats.day.served >= 600, reward: 8000 },
  { id: "rich", text: "Have ¤100,000", test: (g) => g.money >= 100000, reward: 0 },
];
