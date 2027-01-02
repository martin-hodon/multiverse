# Architecture asset generators

Some architecture assets carry arithmetic that is easier to set out in a script than by hand -- window heights
that follow a stair, the bays of a floor's hatch, the columns of an interior order at their angles. These
scripts write those JSON files under `assets/architecture/`:

    towers.py     elements/towers.json      square tower, round tower, viewing tower with its gallery
    temples.py    elements/orders.json, hephaestus.json, parthenon.json, didyma.json (Ionic, dipteral, hypaethral)
    pantheon.py   pantheon.json             (reads the current file and rebuilds its parts: safe to run twice)
    byz.py        elements/byzantine.json   the pieces Hagia Sophia is made of
    details.py    elements/details.json     battlements, balustrade, obelisk, buttresses, minaret, aedicula, portal
    st_basil.py   st-basil.json             nine domed-tower components crowded on a platform, rows of kokoshniki, string courses, the tent to 65m, tented porches; round it Red Square on its OSM plan:
                                            the Kremlin wall (`curtain-wall`, forked merlons) and its towers (`kremlin-tower`;
                                            the Spasskaya with Gothic tiers and its tent), the mausoleum, the Lobnoye Mesto
                                            (writes those)
    taj_mahal.py  taj-mahal.json            the tomb's iwans, chhatris and minarets
    bridges.py (a library)                  bridge TYPES: masonry (+ curved runs), girder, truss, cantilever, arch, suspension,
                                            cable-stayed, bascule, timber; shared decks, railings, piers, anchorages (docs/arch.md "Bridges")
    bridge_assets.py  bridges/*.json        36 bridges from it, famous ones at true size and a generic-<type> each; finishes, catalogue
    frauenkirche.py frauenkirche.json       the stone bell on its drum, corner towers
    zwinger.py    zwinger.json              OSM plan: court, Langgalerie, Bogengalerien with walked roof terraces, corner/Wall/Glockenspiel pavilions with stairs, Kronentor + bridge, Nymphenbad, Sempergalerie halls, Zwingergraben pool (site.moat)
    notre_dame.py notre-dame.json           `gothic()`: the basilica as its nave, flying buttresses, west front, towers
                                            with their stair turrets and terraces, chevet (import it for another)
    cologne.py    cologne.json              `gothic()` with Cologne's numbers, its own `front` and two open spires
    milan.py      milan.json                five aisles in three levels, kinds of pinnacle, the broken gable, open spire, roofs walked on
    shapes.py     (a library)               the profiles' arithmetic: how tall an onion or a bell stands, and where a
                                            tent or an onion has narrowed to a given width (to set a lantern on it)
    florence.py   florence.json             adds the roofs, oculi, tribune morte, lantern buttresses, the pavement, the marble
                                            bands and the nave's seating (safe to rerun)
    dendera.py    dendera.json              the Temple of Hathor (was architecture.js egyptianTemple); its Hathor capitals'
                                            faces come from the `hathoric` order (hathor faces / wigs / features), painted here
    windmill.py   windmill.json             the tower windmill (its sail cross: items/components/windmill-sails)
    tibetan.py (a library)                  the Tibetan palace vocabulary (2026-12-22): Block (a battered rect mass, window places on its
                                            leaning faces), battered, windows (black trapezoid frames + lintels), penbu (band ring, parapet,
                                            coping, gilt mirrors), parapet, gyaltsen, golden_roof (gilt xieshan roofs on little halls, 1-2 tiers)
    russian.py (a library)                  the Russian Revival's masonry pieces (2026-12-22, spilled_blood.py): kokoshnik_outline (round/keeled),
                                            kokoshniki (shield + white rim + mosaic panel, rows/rings), ring_places, cross8, onion (drum with arched
                                            windows and hoods, smooth/faceted/ribbed onion, neck, cross), shatyor (tent with ribbed arrises and dormer
                                            tiers), porch (kryltso: arched piers, kokoshniki, hipped tent, onion), marble_iconostasis
                                            (low marble screen: colonnettes, icon bays, kokoshnik arches, Royal Door)
    potala.py     potala.json              the Potala on OSM (code/tools/archgen/osm/potala.json) and the DEM (osm/potala-dem.json, dem.py):
                                            Red/White Palace, yellow building, Deyang Shar court, zigzag + east stairways, stair tower and
                                            roof stairs (walked to the Red Palace top), the Shol with its OSM walls, gate, towers and houses
    dwellings.py  dwellings/*.json          27 tents and houses of other times and peoples, each with its finish
    modern.py     dwellings/{modern-house,townhouse,bungalow,flats,shop-flats}.json   the `modern` period's houses (2026-11-24): a
                                            detached two-storey house with a carport, a three-storey terraced town house,
                                            an L-plan bungalow, a walk-up block of six flats and the block over a cafe and a corner shop (2026-11-25) -- glazed windows, partitions with doorways, walkable
                                            stairs, furnished by interior.py's rules, windows as glass casements lit at
                                            night (House.glaze: markers from the openings); their finishes and front doors
                                            (doors/dwellings/*); rules by part name, as the town turns the houses
    homes.py      dwellings/{minka,indian-hut,izba,greek-house,egyptian-house,maya-house,
                  viking-longhouse,blackhouse,iroquois-longhouse,roundhouse,yurt,tipi,
                  pit-house,crannog,stilt-house,rondavel,siheyuan,domus,courtyard-house,haveli,pueblo,hogan,igloo,wigwam,beehive-hut,bedouin-tent,
                  bell-tent,pavilion,marquee,wedge-tent,roman-tent}.json HOUSES OF THE PERIODS BUILT AGAIN ROOM BY ROOM (2026-11-24): dwellings.py's shells
                                            made as they were lived in -- rooms and what divides them, the frame, the hearth,
                                            beds, places to sit, store and work (modern.py's House words; enclosure openings
                                            by where they are: `front(x..)`, `back`, `east(z..)`, `west`). The minka: earthen
                                            doma with its clay range, the raised hiroma round a sunk irori with its kettle on
                                            the pot-hook, matted guest room (tokonoma) and sleeping room behind fusuma, the
                                            great post and beams, a veranda, a hip-and-gable thatch. The Indian village house:
                                            living room with charpais, kitchen behind a mud partition (chulha, water pots,
                                            the kothi grain bin, pot shelf), veranda with a charpai and the tulsi altar.
                                            The izba: log walls, the cold seni down its side (buckets, firewood, the loft
                                            ladder), the store behind (barrels, sacks, quern), the warm room's whitewashed
                                            pech by the door (mouth, ledge, sleeper on top), the polati shelf, the women's
                                            corner, the red corner (icon, lamp, table, fixed benches), carved and painted
                                            window frames with open shutters, the ridge log. The Greek house (Olynthos):
                                            andron on its pebble mosaic with three couches and tables, passage, store of
                                            pithoi, shop with its counter on the street, paved court (altar, cistern),
                                            columned pastas with the loom, oikos round its hearth, kitchen with hearth and
                                            flue, bath, thalamos; two tiled lean-tos falling into the court. The Egyptian
                                            house (Deir el-Medina): first room with the shrine platform (lit clos) and stela,
                                            main room under a red palm column with the brick divan and the false door, the
                                            bedroom, the kitchen open to the sky (oven, hearth, quern) with the stair to the
                                            flat roof, its parapet, reed shelter and sleeping mat. The Maya na: doors facing
                                            each other in the long sides, the kitchen end round the three hearth stones and
                                            griddle (metate, water jar, maize baskets, the loft of maize overhead), hammocks
                                            across the sleeping end, the house altar. (A chamfered plan's faces as built: 2
                                            the front, 6 the back, 0 and 4 the ends' flats.) The Norse longhouse: the hall's
                                            long fire in its kerb with the cauldron from a tie beam, the raised platforms
                                            (bedding, chests, the high seat between carved pillars), the byre's stalls and
                                            dung channel, the store; panelled inside (an `interior` part tells the finishes
                                            the walls' inner faces from their outer). The blackhouse: one door for people and
                                            cattle, the byre with stalls, dung channel and peat stack, the kitchen round the
                                            floor fire with box bed, settle, spinning wheel, the closet; turf on the wall heads
                                            (an enclosure's top is a `floor` surface: a rule with `above`). The Iroquois
                                            longhouse: its vault a thin arc `sweep` (round outside, where a `barrel` is a
                                            masonry block) with half-disc `screen` gables; four compartments a side of bunk,
                                            bark screens and shelf, a fire to each pair across the aisle, store vestibules.
                                            The roundhouse: the door between two posts, beds between
                                            wattle screens from post to wall, the cauldron from a post-to-post beam; its
                                            cone set 0.2 over its `seat` (a seat meets the wall at its faces' middles,
                                            so a ring's corners poke through). The ger: stove and pipe through the crown,
                                            khoimor chest and candles at the back, beds either side, the kitchen east; its
                                            roof a 5 cm skin so the poles show inside. The tipi: the liner's ring with its
                                            left-out bay turned to the door (a ring's `place` yaw Q puts bay 0 at +x), the
                                            poles turned half a spacing out of the doorway, robe beds with leaning willow
                                            backrests (`lean`), parfleches; its door a `hide` flap (doors/dwellings/tipi).
                                            The pit-house: a weaving shed -- loom, straw bed, hearth clear of the steps'
                                            way in, quern, jar, wool basket (a roof's inside is a `wall` surface too: put
                                            a `side: in` rule before a `surface: wall` one). The roundhouse and the crannog
                                            share `round_house(h, RO, RI, H, RP, roof_r, roof_rise, Y, turn, loom)`: every
                                            place a bearing from the door, so the crannog's turns to its walkway (+x) on its
                                            platform at Y (a `seat`'s lift is from the ground: the cone's own `at` y stays
                                            0.2, not Y + 0.2; and it comes last of the frame, after what it bears on).
                                            The stilt-house: one room up on posts -- the clay hearth box, sleeping mats,
                                            chest, the low table with the mats round it; jars and rice on the veranda.
                                            The rondavel: the clay bench (umsamo) round the back as a part `ring` over five
                                            bays, its pots set in from its faceted edge (a ring is a polygon: its faces'
                                            middles come nearer than its radius), the
                                            hearth ring, mats, quern, the water pot by the door. The siheyuan: four halls
                                            of partitions, not a `court` part (a court is one open ring
                                            of rooms) -- their lattice fronts are `part_x`/`part_z` with
                                            `windows=[(mid, w, sill, top)]`, `t` and `glass=True` (the
                                            panes painted `painted/lattice`); the gate south-east, the
                                            spirit screen, the festooned gate, kangs, a grey
                                            `hutong-brick` palette. The domus: partitions too, the atrium and
                                            the peristyle each under a `compluvium` roof (falls inward to its
                                            opening; the front block's partitions kept under its slope), the
                                            tablinum's tall openings as `windows` with sill 0. The courtyard house:
                                            two storeys like modern.py's (`flight`, `hole_len`, `tiles` for the slab
                                            open over the court and the flight, `ways`); the upper storey an
                                            enclosure over the north range only, the rest flat terraces behind box
                                            parapets; the ground floors added BEFORE the walls on them (archcheck:
                                            support before support). The haveli: two full storeys and the roof by
                                            the townhouse's dog-leg (two flights, each slab opened over the flight
                                            under it, guards); the dalans' columns repeated storey over storey;
                                            a `surface: ceiling` rule first, or the slabs' undersides take the
                                            floor's pattern. The pueblo: one enclosure per terrace
                                            level, each roof the next one's yard, ladders as steep
                                            flights; vigas as boxes (a column has no `axis`: it stands up).
                                            The hogan: an earth dome that overhangs its walls is not
                                            "carried" (only its lowest 5 cm count) -- set it on a jutting
                                            ring (the corbel course) instead of a `seat`.
                                            The igloo: a `barrel` is the vault alone from its springing up
                                            (walls under it are boxes, banked past the springing for its
                                            thrust) and at yaw Q runs back along -x from its `at`; a dome's
                                            `door` is centred on face 0, half a side off the axis -- turn
                                            the dome by -PI/sides to bring it onto +x. A dome's `pointed`
                                            head ignores `rise` (it peaks far higher): for a beehive use a
                                            semicircular head and `stretch` [1, 1.15, 1]. A `door` marker
                                            always hangs a leaf (doors files only restyle it): an open front
                                            (the Bedouin tent) has none. The camp tents: round_tent() is
                                            the bell tent's and the pavilion's body; canvas door flaps are
                                            the `hide` style recoloured in their doors files.
                                            dwellings.py's REBUILT
                                            skips the keys it writes
    village.py    village/*.json            ... the houses, church, walls, yards, market, apiary, the stone bridge,
                                            the fountain, six fields, the currant rows and the orchard (with finishes)
    harbour.py    components/{quay,pier,mole,pharos,light-tower,lighthouse,stone-lantern,beacon-pagoda,horreum,speicher,kura,
                  treadwheel-crane,polyspastos,jib-crane,ship-shed,boat-slip,fish-market,customs-house}, finishes/*-port (9)
                                            the port's pieces in one frame (y 0 the quay top, +z the sea) and a finish per tradition
    port_sample.mjs harbour/*.json          (node) one harbour per finish, laid out by port.js on a straight shore
    riverside.py  village/fisher-hut, watermill, landing   the fisherman's hut and jetty, the water mill, the river
                                            landing (were village.js / architecture.js code)
    civic.py      village/bakehouse, han, kalancha, kegelbahn   small civic buildings as functions of their numbers (han(W, D)
                                            -- resized to 11 x 10 to find an Ottoman plot); --check compares, writes nothing
    caerphilly.py caerphilly.json           the concentric water castle, its moat (`site.moat`) and tower lifts
    bodiam.py     bodiam.json             the castle in its moat, on its survey (curtain.py, castlekit.py)
    dover.py      dover-castle.json       the Great Tower, its walls cut from layers of masonry, in the inner bailey
    motte_bailey.py motte-and-bailey.json   a castle of earth and timber, on one height function
    sant_angelo.py castel-sant-angelo.json Hadrian's tomb with its ramp, the popes' fortress over it
    trajan.py     trajans-column.json     the column, hollow, its frieze of instanced reliefs
    gobekli.py    gobekli-tepe.json       Gobekli Tepe's enclosure D
    carnac.py     carnac-kerlescan.json   the stone rows of Kerlescan
    skara_brae.py skara-brae.json         the village cut from a grid along its surveyed outlines
    castlekit.py  (a library)             walls, floors, flights, battlements, bridges on a survey's own frame
    relief.py     (a library)             carved figures as flat plates, a few dozen triangles each
                                            (was architecture.js englishCastle)
    versailles.py versailles.json           the palace: blocks, party walls, enfilades, stairs, the Hall of Mirrors; the corps forward, wings set back,
                                            brick Marble Court, stone arms, Ministers' wings under slate, the chapel, grille, water parterres
                                            (was architecture.js baroquePalace)
    hagia_sophia.py hagia-sophia.json       the Byzantine kit at full size, galleries and their stairs
    melk.py       melk.json                 Stift Melk on OSM's plan: Altane, Library + Marble Hall, Kolomanihof, church (twin-tower front, Emporen, drum-dome), Praelatenhof, Kaiserstiege + Kaisergang, bastions; walkable, own finish
    belvedere.py  belvedere.json            the Upper Belvedere, Vienna, on OSM's plan: stepped blocks each under its own copper mansard, octagonal corner pavilions (bell domes), south projection (arches, broken curved pediment, ramps), pool (site.moat); Sala Terrena on 4 Atlantes, Prunkstiege, Marmorsaal, chapel, state rooms; terrace, parterre, sphinxes, cascade into a sunken court (site.dig); writes its finish and doors
    sphinx.py     components/sphinx.json    a baroque garden sphinx (couchant lion's lofts + a woman's bust) on its plinth, `S` long, faces +z (the Belvedere's)
    schwerin.py   schwerin.json             on its OSM plan, irregular: one seven-sided `court` (per-face `depths`, no roofs of its own), differing
                                            wing roofs, town towers, the great tower, gilded dome, copper dome and slender turrets (`stage-tower`:
                                            writes it), portal block, loggia, chapel choir, forecourt, bridge
    karlskirche.py karlskirche.json         round church, drum and dome, portico, the two giant columns
    chichen_itza.py chichen-itza.json       nine battered terraces, four steep stairs, the temple
    sacre_coeur.py sacre-coeur.json         Greek cross on the OSM plan, pendentives, drum + gallery storey + egg dome (`drum-dome`),
                                            4 corner domes, apse mosaic, ambulatory + 6 chapels, campanile, porch + equestrians,
                                            crypt, stair turrets to the roofs and dome galleries (writes its finish)
    horse.py      components/equestrian.json an equestrian statue: horse in lofts, the rider a seated `statue` marker
    stephansdom.py stephansdom.json         hall church, great roof, towers climbed by `tower-stair`
    st_pauls.py   st-pauls.json             (reworked 2026-11-03) Wren's plan from OSM + Parr's plan: outer walls in two storeys
                                            (the upper a screen over the aisles' flats and the hidden flyers), arcades, saucer
                                            domes on pendentives, the crossing octagon, Whispering Gallery, drum, inner dome,
                                            peristyle + Stone Gallery + attic + lead outer dome + lantern (ball and cross at 111 m),
                                            two-storey paired portico, two baroque towers (clock), half-round transept porticoes,
                                            apse, crypt (Nelson); dome stair to the roofs, a shaft stair in the drum to both
                                            galleries, the Geometric Staircase to the loggia (writes its finish)
    parliament.py parliament.json           two `court`s, the ribbed dome, loggias, turrets, pinnacles
    rotonda.py    la-rotonda.json           Villa La Rotonda from Bertotti Scamozzi's measured plates + OSM: `sides` (a part on all four fronts), `course` (a pier
                                            in plan round a stair well, its doors cut course by course); rotonda_paint.py its frescoes and floors as patterns
    bourtange.py  bourtange.json            Vesting Bourtange, the five-bastioned star fort in its state of 1742, from OSM (osm/bourtange.json) + the AHN height model
                                            (osm/bourtange-ground.json): `Heap` (many small solids merged by material), `ribbon` streets, `house()` + `furnish()` for the
                                            forty houses, bridges with drawbridges, gates, casemates, church, synagogue, post mill; bourtange_ground.py the earthworks and moats
    earthwork.py  (a library)               RAMPARTS from an outline and a cross section: `Land` (rings mitred round the bends, `gap` cuts for gates, a triangulated
                                            interior through surveyed points, `y(x, z)`), `delaunay`, `sharpen`
    sanssouci.py  sanssouci.json            Schloss Sanssouci from Knobelsdorff's plan of 1744 + OSM: `enclosure` (openings given as points, put in the nearest face),
                                            `terrace`, `oval_dome`; sanssouci_carve.py the herms and putti as meshes (rounded limbs skinned); sanssouci_paint.py the rooms as patterns
    garnier.py    palais-garnier.json       the Paris Opera from Garnier's own plates + OSM: `wall` (openings by absolute place and height, cut into tiers, mirrored),
                                            `stair` (a flight between two curves as one mesh), `Bal.rake` (a balustrade on a slope), `leaves` (acanthus round capitals), `cloth`;
                                            garnier_paint.py its painted ceilings (our own compositions), mosaic, gilt panels, box fronts as patterns
    st_isaacs.py  st-isaacs.json            from the Commons plan + OSM: podium, body (giant order), N/S 16-column + W/E 8-column `portico`s,
                                            four corner towers (two `tower-stair`s to the roof) with square belfries and gilded domes, stylobate
                                            walk at 43 m (flight from the roof), `drum-dome` (24-column peristyle, attic, ribbed lantern), 40 bronze
                                            statues; inside three naves, crossing on pendentives, iconostasis (malachite/lapis); writes its finish
    berliner_dom.py berliner-dom.json       square church, `drum-dome` with peristyle, corner domes, portal front, roof walk
    alexander_nevsky.py alexander-nevsky.json  Sofia, on OSM's 73x52m plan: cross-in-square on piers/arches/pendentives, gilded
                                            `drum-dome` (20 windows, colonnettes, arched cornice), green semidomes on half rings
                                            (arms, apse), barrel vaults west/bema, five aisles with west galleries + dog-leg
                                            stairs, round east corners, narthex with domed chapels, arcaded porches, bell tower
                                            (belfry, gilded dome, 53 m); three iconostases, thrones, baldachin, chandeliers;
                                            writes its finish and doors
    fishermans_bastion.py fishermans-bastion.json  on its OSM plan: folded arcaded `range`s walked behind battlements,
                                            the Schulek stair, seven towers on their feet, St Stephen's court; the Matthias
                                            Church on the hill (hall `basilica`, its two towers), the Holy Trinity Column
    mainz.py      mainz.json                double-choir basilica on OSM's plan: crypt, Gothic chapels, trefoil west choir, Westturm, Memorie + cloister (Dommuseum), Gotthardkapelle; finish, doors; writes `round-stair-tower`
    moritzburg.py moritzburg.json           on OSM's plan: main body, wings, four round towers (red bells, lanterns), chapel with
                                            Dachreiter, Speisesaal risalit; terrace, ramps, lobe stairs, statues; island,
                                            guardhouses, bridges, lake as a `pool` `_moat`; halls with antlers, two dog-leg
                                            stairs; writes its finish
    el_pilar.py   el-pilar.json             on OSM's 131x69m plan: brick hall church of three naves on cruciform piers,
                                            eleven glazed-tile domes with lanterns (great dome on a buttressed drum),
                                            sail vaults, side and end chapels, plaza front (giant order, portals,
                                            niche, saints); four ~89m towers (stages, clocks, copper helms), the NW one
                                            climbed (stair, lift) to its mirador; Santa Capilla, retablo, coro, coreto;
                                            writes its finish and doors
    sultan_qaboos.py sultan-qaboos.json     `arcade-walk` riwaqs round a court, `portal`s, prayer hall and `drum-dome`,
                                            `omani-minaret`s (writes those and `crenellation`)
    ulm.py        ulm.json                  five-aisled basilica, the west tower of `gothic-tower-stage`s, its
                                            `gothic-octagon-stage` and `gothic-spire`, climbable to 143m (writes those)
    blue_mosque.py blue-mosque.json         `dome-cascade` hall, `riwaq` of `domed-arcade`s, `ottoman-minaret`s (writes those)
    temple_of_heaven.py temple-of-heaven.json   the Hall of Prayer on its three-tiered altar, the court, gate and annex halls
                                            (`chinese-hall`, `palace-wall`, `dougong` components)
    himeji.py     himeji.json               the great keep and three small keeps (`tiered`), watari-yagura, the fan-sloped
                                            stone base (`batter`), the approach stair
    horyuji.py    horyuji.json              the five-storeyed pagoda with its sorin, the Golden Hall, the Middle Gate (`tiered`),
                                            the kairo round the court (a roofed `range`)
    kinkakuji.py  kinkakuji.json            the Golden Pavilion (`tiered`, the first storey under no roof of its own), railed balconies, the
                                            phoenix in `bars`, the sosei on piles; the pond IN FRONT, a `pool` moat with its own level (`z`, `surface`),
                                            rocks and islets; no island, no bridge
    giza_sphinx.py giza.json                the plateau's plan on the compass, the lofted Sphinx, its temple, Khafre's causeway and temples, the queens' pyramids, on the hand-written pyramids (re-runnable)
    outskirts.py [name...]  the sites round the towns (2026-12-30): village/{railway,bus-station,airfield,coach-yard,flea-market...}, `SITES`
    inari_fox.py components/inari-fox.json  the seated fox of an Inari shrine
    fushimi_inari.py fushimi-inari.json     the great torii, the tower gate and halls (`tiered`), the senbon torii: two
                                            tunnels of `components/torii` climbing their paths
    summer_palace.py summer-palace.json     the axis of Longevity Hill on its OSM plan: the Foxiang Ge (an octagonal `tiered`,
                                            jujia skirts seated on its walls) on its stone terrace, the Paiyun Dian and its
                                            court, gates, the Dehui Hall, the Sea of Wisdom (`chinese-hall`s), the hill's
                                            terraces and flights, two pailous, the Long Corridor (a roofed `range`), the lake
                                            (a `pool` moat with a `shore` polygon; the meadow round it, South Lake Island)
    sheikh_zayed.py sheikh-zayed.json       on its OSM plan: the sahn, a `riwaq` of small domes on three sides, the prayer hall
                                            behind its `arcade-walk` portico, three crossings under onion `drum-dome`s, roof
                                            domes, the entrance hall and `portal`, four `omani-minaret`s, pools, platform
    borobudur.py  borobudur.json            on its OSM plan, made symmetric: the foot and five redented square terraces (prisms
                                            notched for the axial stairs cut into them), niched balustrades (`enclosure`s, a
                                            seated Buddha in the first's, a small stupa over every niche), three round terraces,
                                            72 bell stupas in rings of 32/24/16, the great stupa
    angkor_wat.py angkor-wat.json           on its OSM plan, facing west: causeway, ponds, Terrace of Honour; the outer gallery,
                                            the cruciform cloister and the second gallery (roofed `range`s through their
                                            gopuras and corner pavilions), libraries, the battered bakan with its steep stairs,
                                            cross galleries and the quincunx of `shikhara` prangs with lotus-bud finials
    imam_mosque.py imam-mosque.json         on its OSM plan, its qibla axis turned west: the four-iwan court (`range`s of two-storey
                                            niches broken by the iwans' `portal`s), the dome chamber (a crossing) under the
                                            `drum-dome` onion, the qibla `minaret`s, the winter halls, the madrasas, and the
                                            entrance portal and vestibule turned to the square
    colosseum.py  colosseum.json            the Flavian amphitheatre on its four-centred `oval`: facade, three
                                            ambulatories, stairs, vomitoria, three maeniana on their walkways, hypogeum
    pont_du_gard.py pont-du-gard.json       the aqueduct at its real counts and lengths: six arches, eleven, thirty-five, the
                                            conduit roofed with slabs and walked; beds of rock up both banks with flights of
                                            `steep` stairs, the Gardon under it as a filled `pool` moat
    abu_simbel.py abu-simbel.json           Ramesses II's Great Temple: the front cut in the cliff, four seated colossi (statues,
                                            pose `colossus`, one `broken`), Ra-Horakhty's niche, 22 baboons; the rooms on one
                                            axis in a slot in the rock: pillared hall with Osirid kings, second hall, sanctuary
                                            (inner statues `seen` only from the rock or the axis); the kilts carved on the
                                            colossi's laps as lofts; the hill a loft with a `hill scree` bell round its foot
    tikal.py      tikal.json                Temple I: nine terraces with recessed corners and aprons, a 102-step `steep` stair,
                                            the shrine's three corbelled rooms, the roof comb in three stages with the king
    pisa.py       pisa.json                 the tower (ground storey, six galleries of thirty arches, belfry) with its curved
                                            `lean` storey by storey, on its catino; the Duomo: nave and transept, apses, the dome
                                            (a `stretch`ed dome on its oval drum), four loggias on the front
    forbidden_city.py forbidden-city.json   the I-shaped marble terrace of three tiers (balustrades, dragon spouts, imperial ways), the Hall of Supreme
                                            Harmony on its 72 columns (a `pent` and a `hip`, `hips` with their beasts, `dougong` under both eaves, the
                                            throne room), the Halls of Central and Preserving Harmony (`chinese-hall`)
    st_marks.py   st-marks.json             five crossings under onion `drum-dome`s, lanterns and crosses; the west front's portals, marble columns, mosaic
                                            lunettes, terrace and horses (`bars`), ogee gables, `pinnacle` tabernacles; the Campanile, Loggetta, paving
    dome_of_the_rock.py dome-of-the-rock.json  the octagon, its two arcades, the rock, the `drum-dome` in blue tile and gold, four porches, the platform and
                                            its qanatir, the Dome of the Chain
    eiffel_tower.py eiffel-tower.json       four `truss` legs on the published widths, `bars` ribs and rails, the arches and spandrels, three platforms, crown and mast
    japanese.py   (a library)               `phoenix_component` (components/phoenix: pedestal, tail rise; Kinkaku-ji's and Byodo-in's),
                                            `hoju` (the jewel finial), `rail`/`rail_path` (railed balconies, mitred at folds), `deck`,
                                            `corridor_wing` (a raised two-storey corridor folded into an L, open on posts below) (writes those)
    byodo_in.py   byodo-in.json             the Phoenix Hall facing east: the core under its mokoshi (per-face bays, the raised front bay over
                                            the window), phoenixes from `top.ridgeEnds`, the folded wings with their towers, the tail corridor on
                                            posts across the channel, the island in the Aji pond (`pool` with `islands`), pebble beach, bridge
    regensburg.py regensburg.json           `gothic()` without ambulatory: three staggered polygonal choirs (`ambulatory: false`, `sideApse`), the
                                            west towers' octagons and open spires through `gothic(spire=...)`, the Eselsturm placed from
                                            gothic's anchors (`more(add, P, A)`), the `triangle-porch` (writes it), copper Dachreiter
    ottoman.py    (a library)               the Ottoman palace kit: `conical-tower` (octagonal or square shaft, gallery, pointed lead cap,
                                            optional paired columns and pediments above), `ottoman-portico` (columns under a sachak, its
                                            ends), `ottoman-kiosk` (domed pavilion in a colonnade, a flight per door) (writes those)
    topkapi.py    topkapi.json              the ceremonial core: Middle Gate, the Second Court's porticoes from shared corners, the Divan
                                            and treasury and kitchens as `domed-arcade` rows (chimney caps), the Tower of Justice, the Gate of
                                            Felicity's canopy, the Audience Chamber
    manueline.py  (a library)               Manueline pieces: portal doorways (splayed jamb orders on twisted shafts), `front_buttresses`
                                            (buttresses run up into pinnacles), crests and pierced balustrades, `manueline-portal` (the
                                            tabernacle screen of tapering niches) and `mitre-tower` (pinnacled stages, belfry, crocketed spire)
                                            (writes those)
    jeronimos.py  jeronimos.json            the hall church on octagonal piers (`column.twist`, candelabra carving), the south portal, the
                                            west portal and narthex, the bell tower by the coro alto, the two-storey chamfered cloister
                                            (`court.arcade` with buttresses and vaulted walks), the south front of 21 arches, the west tower
    gaudi.py      (a library)               Gaudi's kit: `gaudi-pavilion` (lobed `sweep` roofs, merlons, trencadis surrounds, chimneys),
                                            `gaudi-mushroom` chimney, `gaudi-cross` (the four-armed cross), `hyperboloid-tower`, `hypostyle()`
                                            (Doric grid, outer columns leaning, vaults fitted to the bays, medallions), leaning rubble porticoes
                                            (`lean.each`/`lean.local`) (writes those)
    park_guell.py park-guell.json           the Carrer d'Olot front: rubble wall with medallions, the two pavilions, the double stair round the
                                            dragon between planter walls, the hypostyle carrying the Nature Square, the serpentine bench (a
                                            `sweep`), the portico climbing the hill, the hill itself as terrain
    javanese.py   (a library)               candi of Central Java: `candi()` (redented foot, balustraded gallery, body with kala gates and
                                            niches, diminishing tiers ringed with `ratna`s, 1/2/4 stairs, a cheap variant), `ratna` (vajra,
                                            bell, spike), `paduraksa` gate, `finish_rules()` per temple (writes those)
    prambanan.py  prambanan.json            the inner court (Shiva 47m, Vishnu, Brahma, the vahana temples, apit, kelir, patok), the 224
                                            perwara in four rows (corner ones with two stairs), gates, the court walls
    mesopotamia.py (a library)              Babylon's glazed brick (2026-12-22): RELIEF FIGURES as `screen` plaques cut to their silhouette
                                            (`silhouette` -- the union outline of polygons, pure python), each painted with its own
                                            one-figure pattern (`figure_part`, `plaque_rule`: `whole` + `align: part`; `figure(kind, eps)`:
                                            FINE / COARSE outlines on one frame) -- the aurochs, the mushhushshu dragon, the lion (white or
                                            yellow); `row_places`/`face_yaw`/`walks_right` to set rows on a face; `Merlons` (three-tier
                                            stepped merlons by group, three box parts each); `mudbrick_wall` (a city wall's stretch with
                                            towers); the `babylon …` tiles (brick, light brick, rosettes, merlon, tower edge, archivolt,
                                            inscription, lion plinth edge) written into tiles.json by `install()` (for ur, samarra, Assyria)
    ishtar.py     ishtar-gate.json          the Ishtar Gate in Babylon: the double gate (front in its Pergamon proportions, the ~25 m rear
                                            gate), both chambers, wings with side doorways, the city walls' stubs, the 180 m Processional
                                            Way between its lion walls (120 lions), the bulls and dragons in relief; OSM plan
    historicism.py (a library)              19th-c. castle-villa kit: `cone-turret` (1-4 storeys, up to 32 sides, conical cap), `oriel`,
                                            `castle-tower` (stages, bartizans, clock via `clock-dial`); `gable()`/`gabled()` (pointed or
                                            stepped gable screens with their roof), `storey_row`, `block`, `crest_rect`, `parapets`,
                                            `turret_at(add, name, x, z, y, about, **p)` (a cone-turret placed, its cap from R; drachenburg, neuschwanstein),
                                            `round-keep` (Hohenzollern's round towers: storeys, corbelled gallery, cone | battlement |
                                            platform crown) (writes those)
    drachenburg.py drachenburg.json         the villa on its terrace and mound, Nordturm, Kunsthalle, round bastion with flank flights and
                                            gatehouse, garden and fountain, the Vorburg
    hohenzollern.py hohenzollern.json       Burg Hohenzollern on OSM's plan: the bastion ring, the serpentine road (Adlertor twice,
                                            Wilhelmsturm loop, Zwinger loop, the Rampenturm's helix), the Torturm, the four ranges round
                                            the court (Grafensaal rib vaults, Stammbaumhalle, library, royal rooms; state stair, Wartturm
                                            spiral), the round towers (components/round-keep, written by historicism.py), both chapels
    neoclassical.py (a library)             `block` (storeys, pilasters, balustrade via `Balusters`), `temple_front` (portico + pediment),
                                            `grand_stair`, `dome_on_drum` (peristyle drum, attic, windowed ribbed dome), `tholos` (writes it)
    us_capitol.py us-capitol.json           Bulfinch's centre, the cast-iron dome and tholos, the Senate and House extensions, the west terraces
    baroque.py    (a library)               `baroque-helm` (stacked bulbs/lanterns, `lanterns: one|two`), `twin-tower-front` (stacked paired
                                            orders, pediment, clocks, every helm param as `h<Param>`), `basilica_body()` (nave/aisles/transept
                                            with barrel vaults and lunettes) (writes those)
    clocks.py     (a library)               `clock-dial` (plate, chapter ring, hour marks, hub, hands; R t ring marks mw hw hour minute;
                                            origin on the wall face, facing +z) (writes it)
    fulda.py      fulda.json                Dientzenhofer's twin-tower front over the Domplatz, the nave, the crossing drum dome, the domed
                                            side chapels, the obelisks
    frauenkirche_munich.py frauenkirche-munich.json  the brick hall church (gothic.js `hall` with eaveRise/aisleDoors/buttressIn/pent),
                                            the two towers with `welsche-haube` caps (written here), clocks, the west portal
    roman_baroque.py (a library)            `curved-colonnade` (rows of columns on an arc with entablature, roof, saints, piers),
                                            `arc_points`, `obelisk`, `fountain`, `giant_front` (Maderno-style giant order front) (writes those)
    st_peters.py  st-peters.json            Maderno's front, the cross plan with apses, Michelangelo's dome (drum-dome: paired columns, rib
                                            pairs, lucarnes, lantern), the minor cupolas, Bernini's colonnade, piazza retta, obelisk, fountains
    late_gothic.py (a library)              Saxon late-Gothic kit: curtain-arch (`curtain` head) windows, `castle_window`, `Frame`,
                                            `lucarne_row`, `wing`/`storeys`, `wendelstein` (open spiral stair tower), `lucarne` (writes those)
    albrechtsburg.py albrechtsburg.json     the palace on the Burgberg with the Grosser Wendelstein, and Meissen Cathedral beside it
    neogothic.py  (a library)               Gothic Revival kit: `Rect`, `facade_block` (arcade/loggia/upper storeys, pinnacled piers),
                                            `turret`, `gothic_tower`, `flyer_ring`, `gothic_dome` (16-sided drum, oculi, ribbed dome,
                                            pinnacle rings), `arcade`, `great_gable` (rose), `risalit`
    perpgothic.py (a library)               Perpendicular Gothic (2026-12-23, westminster): `perp` (panel tracery), `flight_to` (a flight by its
                                            foot and direction), `hammerbeam` (trusses as screens), `clock_face` (dial in a square surround
                                            with spandrels and bezel), `rooms` (an enfilade on an axis: cross walls with doors, floors,
                                            ceilings, interiors), `benches` (a debating chamber's tiered rows)
    parliament.py parliament.json           the Hungarian Parliament: river front with arcade and risalits, the dome, the two chambers, end
                                            pavilions, courts, river towers with open spires, the land-front porch
    thai.py       (a library)               Rattanakosin kit: `thai-roof` (stacked, telescoped tiers with green eaves), `thai-gable` (na ban,
                                            bai raka, chofa), `thai-hall`/`thai-cross` (platform, pillars, walls, roofs), `thai-spire`
                                            (prasat spire), `chedi` (bell, lotus rings, spire), `prang` (redented tower, lean variant), `thai-wall`
                                            (merlons), `thai-gate` (prang/crown), `yaksha`, `seated-buddha`; `hall`, `cross`, `gate`, `wall_run` (writes those)
    grand_palace.py grand-palace.json       Grand Palace + Wat Phra Kaew (OSM): the ubosot with the Emerald Buddha, the upper terrace (chedi,
                                            mondop, Thep Bidon, Angkor model), 8 prangs, the cloister with gates and 12 yakshas, Chakri,
                                            Dusit, Maha Monthien, Boromphiman, the outer court's offices as windowed wings and courts
                                            (OSM outlines cut into oblongs), walls, forts, lawns (writes its finish and doors too)
    qasr_al_nur.py qasr-al-nur.json         Qasr al-Nur, an ORIGINAL Persian garden palace (design document in its docstring): entrance
                                            pishtaq + domed vestibule, the Court of Water (two-storey jali arcades, reflecting pool, wind-
                                            catchers), the four-iwan court with fountain, hammam + library wings, the chahar bagh (sunken
                                            parterres, channels, cypresses, domed pavilion, talar walks), the audience hall (four vaulted arms,
                                            double-shelled ribbed onion on a jali drum, minarets, throne); writes its finish and doors too
    aurea.py      aurea.json                Bibliotheca Aurea, an ORIGINAL neoclassical library + observatory (design document in its
                                            docstring; module 4.5 m, plan 3:5:8): water parterre, cascade stair, Court of the Muses
                                            (colonnades, 18 statues, Urania fountain), core cube + hexastyle portico round the domed ROTUNDA
                                            (giant columns, 2 galleries, stacks, coffered inner dome + painted sky, corner spirals to the roof
                                            kiosks), peristyled drum-dome; barrel-vaulted gallery halls with spirals; Cabinet of Globes and
                                            Observatory pavilions; upper garden + exedra; writes its finish and doors too
    yunding.py    yunding.json              Yunding Temple, an ORIGINAL Chan mountain monastery (design document in its docstring; module
                                            6 m, main hall phi-rectangle, pagoda taper 1/phi): pailou + 108 steps, four terraces on one axis --
                                            Hall of Heavenly Kings between bell + drum towers, cloistered court with side halls, double-eaved
                                            Mahavira Hall (triad, arhats, coffers), 7-storey octagonal PAGODA (balconies, stairs to the top),
                                            sutra library + pavilion; side garden with moon gate, pond (site.moat), zig-zag bridge; hills.
                                            Writes its finish, doors and the new components/shishi.json (seated guardian lion)
    notre_dame_garde.py notre-dame-garde.json  Notre-Dame de la Garde, Marseille (OSM + Wikipedia): the fort's bastion terraces
                                            (drawbridge, double approach stair, lift tower and its bridge, east terrace, casemates), the
                                            crypt in the rock (segmental barrel, chapels, the Vierge au Bouquet), the upper church in green
                                            and white courses (three cupola bays, crossing on pendentives, octagonal drum-dome, apse on red
                                            granite columns, gold mosaics, marble), the square tower (porch, arcaded stages, belfry,
                                            angels, campanile) with the 11 m gilt Virgin and Child (statuary.py `madonna`); finish + doors
    chenonceau.py chenonceau.json           Chateau de Chenonceau on the Cher (OSM plan, photo heights): the logis on its two mill piers
                                            (mill-race vault, bridge + flight to the forecourt), corbelled corner turrets, the steep slate
                                            roof with Loire lucarnes and chimneys, chapel with apse + rib vault, library on corbels; inside
                                            the rib-vaulted vestibule, rooms on both floors, the rampe-sur-rampe stair; Bullant's 2-storey
                                            gallery on de l'Orme's 5-arch bridge (cutwaters, bastions, oculus dormers, chequered floor);
                                            Tour des Marques on the forecourt island; Diane's + Catherine's parterres; the Cher as a
                                            site.moat pool (OSM river + canal shore, islands). Writes its finish, doors and the new
                                            components/loire-turret, loire-dormer, oculus-dormer
    church.py     furniture/ (six pieces)   a Gothic church's furnishing (2026-12-26): winged altar, stalls, pulpit, font, crowns of light, triumphal cross;
                                            `furnish` sets them out, `finish`/`dress` put their rules before a building's own finish
    interiors.py  (a library, and a script) the older churches' insides: walls in storeys, ceilings, altarpieces; `apply(name)` last in their generators
    lettering.py, paintkit.py (libraries)   raised inscriptions as `bars`; a building's own patterns written into a family's file (`add_patterns`)
    pantheon_paint.py                       the Pantheon's marbles and finish
    kit.py        (a library)               what the generators share: `Doc` (parts, components, slabs, write), `at`, `wall_at`
                                            (a `wall` CENTRED on its line -- a wall stands behind its face, local z -t..0, unlike
                                            a box or an arch), arch heads (`horseshoe`, `lobed`), `tiles`/`split` (paving cut round
                                            holes, in pieces), muqarnas (`muqarnas`, `muqarnas_box`, `muqarnas_dome`), `plant`
                                            (orange, palm, cypress) and `hedges`. Import it rather than copying a helper.
                                            For scripts with their own `add(name, part)` (pass it first, or functools.partial):
                                            `finial(add, ...)` (spike + balls), `line_wall(add, ...)` (a wall on a middle line),
                                            `ribbed_dome(add, ...)` (Timurid melon dome: drum, onion, `ribs`, finial; 2026-12-21),
                                            `arch_outline(w, h)` (a round-headed outline for a flat `sweep` panel placed by `at`:
                                            doors, niches), `index_add(...)` (assets/index.json entries under the index lock)
                                            `cross_plan(w, arm)` (a Greek cross's plan points), `talud_tablero(add, ...)`
                                            (Teotihuacan's sloping talud + framed tablero stages, instanced), `merlon_ring(add,
                                            ...)` (merlon boxes round a rectangle's edges) (2026-12-21)
                                            2026-12-21 (refactor, outputs byte-identical): `onion_h` IS shapes.onion_height (one
                                            formula); `door(at, w, h, head, glass=False)` -- glass=None writes no glass key --
                                            used by dendera, zwinger, aurea, st_pauls (crown at h: h - w/2), angkor_wat,
                                            imam_mosque, tikal, ur, chichen_itza, dome_of_the_rock, great_wall, neuschwanstein,
                                            sheikh_zayed; `parts, build, add = parts_build()` (Doc's add: a name given twice
                                            raises) in place of each script's own add(n, d); `write_json(rel, obj, indent=1,
                                            ensure_ascii=True)` for every `open(join(ROOT, ..)).write(json.dumps(..))`;
                                            `write_component(name, doc)` (thai, javanese)
    doric.py      (a library)               the DORIC FRIEZE as a kit (2026-12-22, Brandenburg Gate): `triglyph_axes(cols, per_bay)` -- the
                                            triglyphs over a row of columns, any number of bays between two (the gate's 4 over its middle
                                            passage, 3 over the others), `doric_frieze(D, prefix, runs, ...)` -- each triglyph carved
                                            (plate, three glyphs, cap; or one block, `glyphs=False`), taenia, regulae, guttae, mutules --
                                            and `doric_entablature(D, prefix, x0, x1, z0, z1, y, ...)` (architrave, frieze, cornice with
                                            its cyma, the frieze on the faces named); the metopes are the frieze's face, painted by a tile
                                            of eight (greekgen.py `brandenburg-metopes`, `metopes-*`) whose bay joints fall on the triglyphs
    quadriga.py   (a library)               the QUADRIGA (2026-12-22): `quadriga(D, prefix, x, y, z, S=, yaw=, figure=, standard=)` --
                                            four riderless components/equestrian horses abreast, the outer pair fanned, draught barrels
                                            and necks over them, yoke, rising pole, the two-wheeled car, its figure (a `statue`), and
                                            a standard (wreath, cross, eagle) beside it
    triumphal.py  (a library)               the ROMAN TRIUMPHAL ARCH as a kit (2026-12-22): `triumphal_arch(D, W, T, Y0, passages, YE, ...)`
                                            -- the body wall with its passages cut round and LINED (a `coffered-barrel` vault on jamb
                                            linings: the clear width the passage's own, the lining's feet the imposts), archivolts and
                                            keystones, columns free-standing on pedestals (or engaged) before pilasters, entablature and
                                            cornice broken forward over every column, the attic (solid, or hollow with a chamber) with
                                            its strips, statue plinths, inscription and relief panels, and a newel stair in a shaft in
                                            an end pier up to the attic; returns the heights and lines to decorate by. `ring_rects`
                                            (a rectangle as pieces round a hole). Used by constantine.py (arch-of-constantine.json:
                                            OSM-oriented, its fence, the stair in the west pier); Titus's, Severus's arches would be calls
    geom.py       (a library)               plan geometry the generators had copies of (2026-12-20): `area2` (shoelace, NOT
                                            halved) / `area`, `clip` (Sutherland-Hodgman, f >= 0), `inside(x, z, poly)` /
                                            `inside_pt(p, poly)` (they measure an edge's crossing from opposite ends: not
                                            interchangeable on an edge), `seg_d`, `arc` (degrees, r3), `rot` / `turned` (r4),
                                            `wall_line(a, b, t)` (a wall centred on a -> b: L, x, z, yaw) / `wall_line_at`
                                            (the same by sin/cos of the yaw, r4 -- may differ in the last place), `along`
    minoan.py     (a library)               the Minoan kit (2026-12-22, knossos): `columns(D, name, pts, H, r)` (red shafts
                                            narrowing to the foot, black cushion capitals and abacus; returns the shafts/caps/
                                            bases names), `horns(D, name, places, S)` (horns of consecration), `pithoi(D, name,
                                            pts, H, R, bands)` (storage jars with rope bands); `python3 minoan.py patterns`
                                            writes the frescoes (painted/minoan griffins, bull, dolphins, procession, spirals)
                                            into assets/patterns/painted.json, idempotently
    stairs.py     (a library)               stair placements (2026-12-20): `flight_foot(foot, d, w)` (a flight by its foot's
                                            middle and a unit direction), `flight_top(x, z, d, w, L)` (by its top edge's middle,
                                            d "+x".."-z"), `dogleg(...)` (a dog-leg `staircase` dict), `top_flight(x, z, d,
                                            y0, y1, w, run, rise)` (the whole `flight` part by its top edge + its length:
                                            grand_palace, yunding), `flight_way(x, z, way, w)` (placement by the foot and a
                                            compass way "n"/"s"/"e"/"w": angkor_wat, summer_palace). Each kept to the copied
                                            arithmetic: converting a script must leave its output byte-identical (cmp it).
                                            (2026-12-22, chambord) `double_helix(levels, R, r0, a0, landing, ...)`: the
                                            DOUBLE-HELIX stair -- two `spiral-stair` flights round one open core, B half a
                                            turn from A, each a whole turn a storey with a landing at every floor of
                                            `levels`; returns the parts and each flight's exit bearing (leave the floor's
                                            balustrade open there); checks the headroom under the other flight
                                            (2026-12-22, djenne) `switchback(flights, rise, run, w, gap, depth, at)`: a
                                            stair tower's SWITCHBACK -- one `staircase` of flights going back and forth
                                            on two lanes, a landing across both at each end (the roof stairs of Djenne).
                                            (2026-12-22, samarra) `outer_spiral(cx, cz, y0, R0, turns, rise, tread, batter, ccw, pitches, strips,
                                            landing, foot)`: a RAMP WOUND ROUND THE OUTSIDE of a cone (the Malwiya), each turn's wall on the
                                            turn below, the first turn cut in `foot` pieces so nothing sinks under y0 -> (parts, info: ro/y/t_of/
                                            xz/core); `spiral_core(info, y0, y1)`: the cone inside as drums under 2 m (so the reach check does
                                            not read the turns' undersides inside one tall solid as a room)
                                            (2026-12-23, tokyo_tower) `drifting_spiral(start, d0, y0, y1, target, w, rise, run,
                                            half, nmin, nmax)`: a square spiral of `flight`s with their own landings whose loop
                                            follows `target(y)` -- up a leaning lattice leg; returns each flight's placement,
                                            foot, direction and box
    sahel.py      (a library)               the SUDANO-SAHELIAN kit (2026-12-22, djenne): `pinnacle` (sugarloaf), `pilaster`
                                            (an engaged rounded buttress loft running on into its pinnacle; `lean` for a
                                            battered face), `mud_block` (battered block, soft corners, back upright: a
                                            tower, gate block, corner buttress), `face_out` (a pilaster's front at y, for
                                            torons), `egg`. Torons stay kit.torons/toron_part. Used by djenne.py (Timbuktu,
                                            Mopti, Agadez, San would be calls)
    parts.py      (a library)               the village family's part constructors over places (riverside, harbour, caerphilly):
                                            `at(*pts)`, `box`, `col`, `item`, `marker`, `write_asset` -- one copy, not three;
                                            and (2026-12-01, civic.py) `enclosure`, `opening`, `roof`, `dome`
    interior.py   (a library)               INTERIOR DESIGN BY RULES (2026-11-24): `furnish(house, Room(kind, x0, z0, x1, z1, y,
                                            doors, openings, windows, blocks, ways))` furnishes a room from what it is --
                                            bedroom, living, kitchen, bath, wc, study -- instead of coordinates written for
                                            it: every piece's back to a wall, nothing in a door's swing or a way through,
                                            nothing over a window's sill before it (a desk under one), each piece's working
                                            room kept (the bed's sides, the kitchen's strip, the sofa's knees); the bed's head
                                            to a wall without a door, a wardrobe in a corner, the sofa facing the television
                                            with the coffee table between, the fitted run along a blind wall, the dining
                                            table in the clear middle. Sizes are measured from the items themselves
                                            (bounds.mjs). What does not fit is left out and printed. modern.py's three houses
                                            are furnished by it
    bounds.mjs    (a tool)                  `node code/tools/archgen/bounds.mjs items/modern/furniture/bed ...` -> each item's box
                                            as items.js builds it, JSON
    deadparams.py (a lint)                `python3 code/tools/archgen/deadparams.py [key ...]` -> the params a definition declares
                                            and nothing names (nor the engine reads: its ENGINE set). Pruned 2026-11-25:
                                            florence (14, popped in florence.py), arena, basilica, village/church; left: the
                                            acropolis/temples/harbour ones -- those generators no longer reproduce their files
    andalusi.py   components/{cordoban-arcade,cordoban-lantern,alminar,bab,nasrid-portico,qubba,torre}
                                            al-Andalus's pieces: Cordoba's two-tier arcade (horseshoe under round arches,
                                            voussoirs), its ribbed lantern dome, the square minaret (storeys, windows, blind
                                            band all params), the gate in its alfiz; the Nasrid portico (columns single or
                                            paired, lace wall over stilted or lobed arches, ceiling, eave, shed roof), the qubba
                                            (square hall, drum of windows, squinch deck, dome lined with muqarnas, pyramid roof),
                                            the torre (a tower round a core, its hall storey with windows, merlons or a roof)
    cordoba.py    cordoba.json              The Great Mosque of Cordoba as al-Hakam II and al-Mansur left it (c. 988; no
                                            Christian work): the hall's 19 naves of `cordoban-arcade`s, the maqsura's lobed and
                                            interlaced arches under its ribbed domes, the mihrab, the court of oranges and
                                            palms, the alminar, the walls with their buttresses and babs; finish + doors
    alhambra.py   alhambra.json             The Alhambra under Muhammad V (c. 1370-91; no Christian work -- what is left out is
                                            in its docstring): the IGN 5 m terrain (alhambra_dtm.txt) cut level under every
                                            site, platforms under them; the OSM wall ring and the Alcazaba's as sweeps with
                                            breastwork and merlons, 33 towers (`torre`, Comares with the Ambassadors' hall,
                                            the gates with `bab`); the Mexuar, Cuarto Dorado, Comares and the Myrtles, the
                                            baths, the Lions (porticoes, pavilions and Two Sisters/Abencerrajes as `qubba`,
                                            the fountain of 12 `couchant-lion`s), Lindaraja, the Partal; the mosque where
                                            Santa Maria stands, its baths, three medina palaces, ~100 houses; across the
                                            ravine the GENERALIFE in its own turned `Frame` (Court of the Water Channel,
                                            porticoes, west gallery + mirador, Sala Regia, Ismail I's tower, Sultana garden,
                                            entrance courts and stair, the water stair's flights to an oratory, the
                                            orchards), the Albercon Arabe, the Silla del Moro; finish + doors
    wooden.py     (a library)               the Russian North's wooden churches (2026-12-20): `log_frame` (a srub on any plan,
                                            its log ends at the corners), `bochka` / `bochka_profile` (the keel-shaped barrel
                                            roof as a `sweep`), `shingle_onion` (drum, skirt ring, aspen-shingled onion,
                                            eight-pointed cross; one size, many places), `log_fence` (logs on a boulder
                                            footing under a board roof), `tent` (an octagonal shatyor with its flared skirt), `iconostasis` (2026-12-22: the
                                            screen of icons in tiers, gilt frame, royal and deacons' doors)
    kizhi.py      kizhi.json                the Kizhi Pogost on OSM's plan: the Transfiguration (great octagon, two-stepped
                                            arms, two more octagons, bochkas, 22 domes), the Intercession (crown of 8 + 1),
                                            the tented bell tower, the log fence with its gate and corner tower; finish
    machu_picchu.py machu-picchu.json       Machu Picchu on OSM's footprints: the saddle on its cliff and flank terraces, the
                                            plaza, the eastern sector's step, the south rising in terraces to the gate and
                                            the Guardhouse, ~90 gabled houses on their platforms (7 thatched), the Sacred
                                            Plaza's temples, the Torreon on its rock, the Intihuatana hill, Huayna Picchu
    great_wall.py great-wall.json           the Great Wall at Badaling on its OSM line (2026-12-22): 2.6 km on `curtain.py`
                                            (battered outer face, yuqiang, treads where steep, stepped merlons with shot
                                            holes) from the south section past the pass fortress (both gates, stairs up from
                                            its court) up the north section to North Tower 8 and round the loop to North
                                            Tower 12; fourteen dilou (hollow storey, arched windows, stair to the battlemented
                                            roof, two guard houses); the ground from an SRTM extract (osm/great-wall-dem.json);
                                            beacon tower; finish. GW_CHECK=s0,s1 writes a stretch alone for the reach check
    registan.py   registan.json             the Registan, Samarkand, on its OSM plan (2026-12-22): Ulugh Beg, Sher-Dor and
                                            Tilya-Kori each a timurid.py `madrasa` (pishtaq, vestibule, wing halls, hujra
                                            ranges round the court, iwans on the axes, minarets -- Ulugh Beg's NE and
                                            Sher-Dor's leaning), Sher-Dor's melon domes and its tigers, deer and suns as
                                            swept panels, Tilya-Kori's mosque gilded inside (kundal) under its ribbed dome
                                            (hollow drum, squinch decks, mihrab, minbar); paved square, steps, terrace; finish
    timurid.py    (a library)               TIMURID/SHAYBANID pieces (2026-12-22, registan): `Frame`, `pointed_outline`/
                                            `pointed_band` (sweep profiles), `panel` (flat figure proud of a face), `pishtaq`
                                            (portal frame + iwan, blind or with its door, muqarnas, alfiz, arch band, the
                                            tunnel's closing wall), `melon_dome` (kit.ribbed_dome + kufic girdle),
                                            `bannai_minaret` (tapering shaft, inscription bands, muqarnas gallery, lantern;
                                            `lean`), `guldasta`, `band_polygon` (a range's mitred band), `niche_frame` (a niche's
                                            tiled frame + spandrels as one outline), `madrasa` (the whole court
                                            building from a dict: paving under it all, cells on a plinth, the facade
                                            niches framed)
    chasovnya.py  village/chasovnya.json    the village chapel (was hand-written): its log ends and shingle onion from wooden.py
    wild_goose_pagoda.py wild-goose-pagoda.json  the Giant Wild Goose Pagoda, Xi'an: seven square brick storeys with pilaster
                                            bays, arched doorways, corbelled brick eaves, pyramid + finial, platform and stair
    shwedagon.py  shwedagon.json            the Shwedagon, Yangon: square and octagonal terraces, the turned profile (bell,
                                            bands, alms bowl, petals, banana bud) as one `loft`, the hti, 64 small stupas
    hawa_mahal.py hawa-mahal.json           the Hawa Mahal, Jaipur: five storeys stepping in, ~900 jharokha windows on
                                            octagonal oriels with domed caps, chhatris on the crown
    brihadisvara.py  brihadisvara.json      the Brihadisvara, Thanjavur, on OSM's plan (2026-12-24): the vimana's walls, ambulatories, stair and hollow as one `Solid`, its
                                            pavilions as instanced pieces in stepped sizes, two gopuras, the cloister, seven shrines (`shrine`); chola_carve.py its figures,
                                            brihadisvara_paint.py its murals, signs and finish
    konark.py        konark.json            the Sun Temple of Konark complete as about 1250, on the ASI's plan and OSM's (2026-12-25): placing and text; konark_kit.py the Kalinga
                                            temple's parts (ribbed plans, mouldings, pidha and rekha roofs, wheel), konark_carve.py its figures, konark_paint.py friezes and finish
    matsumoto.py     matsumoto.json         Matsumoto Castle, on the measured drawings of the 1930s and OSM's plan (2026-12-25): the five linked buildings and their rooms; matsumoto_kit.py
                                            the parts of a Japanese keep (storey walls, pent roofs, gables, lattices, loops), matsumoto_site.py stone bases, moat, garden, gates and finish
    pena.py          pena-palace.json       Pena Palace, Sintra, on the plans of a Porto thesis and OSM (2026-12-25): New Palace, monastery, chapel, terraces, wall walk, rooms of 1910;
                                            pena_kit.py masonry, pena_palace.py New Palace, pena_old.py monastery, pena_site.py terraces and hill, pena_rooms.py furnishing, pena_paint.py finish
    st_sophia_kyiv.py  st-sophia-kyiv.json  Saint Sophia's, Kyiv, on the measured plans (2026-12-25): every line of piers a wall with the arches of two storeys cut in it
                                            (`seg`), equal ones one part; thirteen domes under their Baroque caps (`pear`), six more, the bell tower and the yard on
                                            OSM's plan; st_sophia_kyiv_paint.py its mosaics, frescoes, opus mixtum and iron floor; st_sophia_kyiv_baroque.py its stucco, gables, pear domes, bells and the Zaborovsky gate
    meshkit.py    (a library)               `Solid` (boxes added and cut, drawn as one closed skin), `Mesh` (boxes, lathed rings, plates), `band` (a moulding round
                                            a contour), `thin` (a figure's triangles brought down to a number)
    meenakshi.py  meenakshi.json            the Meenakshi Temple, Madurai: four gopurams (granite base, nine figure storeys,
                                            painted figures on the ledges, barrel crown, kalashas), the compound wall, the
                                            Golden Lotus Tank with steps, corridor and lotus, the gilded vimana
    chrysler.py   chrysler-building.json    the Chrysler Building, New York: setbacks to a notched shaft, hubcap frieze and
                                            radiator caps, eagles, the stainless crown (seven tiers of `arch_outline` arches,
                                            triangular windows swept as rotated profiles), the needle
    sydney_opera.py sydney-opera-house.json the Sydney Opera House: red granite podium, Monumental Steps, the two halls' and
                                            the restaurant's shells as `loft`s whose undersides slope from the tip to the
                                            podium (the glass walls, finished by `facing`), the harbour
    burj_khalifa.py burj-khalifa.json       the Burj Khalifa, Dubai, at its true 828 m: a hexagonal core, three wings set back
                                            27 times in a spiral, the narrowing core and spire, curtain-wall pattern
    brasilia_cathedral.py brasilia-cathedral.json  Niemeyer's cathedral: sixteen boomerang ribs (one `loft` with its sections'
                                            middles on the curve, turned 16 times), glass of revolution, pool, ramp, bell
                                            tower, evangelists, baptistery
    atomium.py    atomium.json              the Atomium, Brussels: nine spheres on a body-centred cube stood on a corner, the
                                            tubes as `sweep`s (section drawn 1/cos(slope) tall to come out round), bipods
    gateway_arch.py gateway-arch.json       the Gateway Arch, St Louis: the published weighted catenary, its equilateral
                                            section as `loft`s of exponent 1 with one half left out (a triangle) -- legs
                                            sliced level, the top sliced upright
    teotihuacan.py teotihuacan.json         Teotihuacan on its OSM survey and DEM (2026-12-22, rebuilt): the Avenue of the Dead 2.3 km
                                            (the gentle rise north, six sunken plazas between cross walls), 66 surveyed platforms with
                                            stairs to the avenue or the Moon's plaza (a stair turns to a free side where another stands in
                                            its way), the Sun (five talud bodies, Adosada, the stair double on the first body), the Moon
                                            (four bodies, adosada stepping out with its stair, the summit stair), Quetzalpapalotl's patio,
                                            the Ciudadela (four platforms, 15 small pyramids, altar), the Temple of the Feathered Serpent
                                            with its west front's heads and the later Adosada; compounds as walled plinths
    mesoamerica.py (a library)              Teotihuacan's pieces (2026-12-22): frame/yaw_facing (a piece's front, local +z), tt_stack (a
                                            TALUD-TABLERO platform: crepidoma core + the tableros' frames; returns the top and its inset),
                                            stair (a steep stair up a platform's front with alfardas and dados, from its top edge down to
                                            wherever its steps reach), talud_bodies (a stepped pyramid of battered bodies and terraces),
                                            serpent_head (the Feathered Serpent's head in its feather collar), war_headdress (Cipactli)
    hassan_ii.py  hassan-ii-mosque.json     the Hassan II Mosque, Casablanca, on its OSM survey and 3D parts (2026-12-22): the platform
                                            on the coastline (sea N, W and the cove; parapet, breakwater), the prayer hall 204 x 102 (doors
                                            under alfiz and canopy, windows, eave at 27, raised middle to 40, green skirt to 50, the
                                            sliding roof to 60 between its silver rail bays); inside the middle nave's arcades, the
                                            women's mezzanines on screened arcades with stairs, cedar ceilings, chandeliers, the
                                            mihrab chamber; the ablution hall below (lotus fountains, stair from the court); the
                                            minaret at 45 degrees (panels, sebka, bands, terrace + stepped merlons at 172, lantern,
                                            dome, jamur; a lift in its core to the lantern); the court's galleries and pavilions;
                                            the half-round madrasa; the esplanade's wings, covered walks and fountains
    maghreb.py    (a library)               the MOROCCAN kit (2026-12-22, hassan_ii): `brise` (the pointed horseshoe head: profiles.js
                                            `pointed` + `over`), `brise_crown`, `brise_outline`/`brise_band` (sweep profiles), `Face`/
                                            `face_on` (a face's frame), `portal` (alfiz, voussoirs, zellige spandrels, cedar beam and
                                            green-tiled canopy; bronze leaf if blind), `sebka` (raised lozenges), `sebka_net` (the
                                            interlaced net as chevron strands), `tiled_eave`, `stepped_merlons` (three tiers and a
                                            pointed cap), `lotus_fountain`, `riwaq` (court gallery: arcade, back wall with doors
                                            and blind arches, deck, hip roof), `colonnade` (a covered walk along a polyline)
    secession.py  secession-building.json   the Secession, Vienna, on its OSM outline (2026-12-22): entrance block between four pylons,
                                            the openwork laurel dome (2,500 leaves, 311 berries), motto and VER SACRUM, Gorgons, owls,
                                            wreath-bearers, laurel trees and garlands, turtle bowls, Mark Antony; vestibule, wing rooms,
                                            top-lit hall, transverse hall, stair to the basement and the Beethoven Frieze room
    jugendstil.py (a library)               Secession / Art Nouveau ornament: Jugendstil capitals (lettering), laurel Leaves on faces,
                                            laurel_tree, festoon, leaf_band, owl, gorgon, wreath_bearer, frieze_figure, leaf_dome
                                            (openwork leaf sphere on an iron frame), turtle_bowl
                                            (a `bars` frame and leaf clusters), the inscription and the glass-roofed hall
    escorial.py   el-escorial.json          El Escorial: the gridiron of granite ranges, corner towers with slate spires,
                                            frontispiece, basilica front, towers and dome on its drum, the king's palace
    palace_culture.py palace-of-culture.json  the Palace of Culture and Science, Warsaw: stepped cross-plan stages with
                                            crenellated attics and pinnacles, clock, spire to 237 m, the lower wings
    lalibela.py   bete-giyorgis.json        Bete Giyorgis, Lalibela (OSM outline, 12.4 m cross, 12 m high): the monolith below grade
                                            (y 0 the rim, `site.dig`) in its 22 m pit cut from six rock blocks, caves in the walls;
                                            the trench from the west (two flights, a landing, a tunnel); stepped plinth, doors,
                                            Aksumite frames with monkey heads, ogee windows, nested roof crosses; inside the
                                            cross hall, crossing arches, the sanctuary under its carved dome
    golden_gate.py golden-gate-bridge.json  the Golden Gate Bridge (2026-12-21): 1280 m main span, two Art Deco towers (fluted legs stepping in
                                            at four portal struts, stepped opening heads, X-bracing under the deck), the main cables as `sweep`s
                                            (parabola + side-span sag, sharp at the saddles), hangers every 15.2 m, Warren stiffening trusses,
                                            pylons, anchorages, Fort Point and its steel arch, the headlands as `terrain`s; International Orange
    djoser.py     djoser.json               the Step Pyramid of Djoser on OSM's plan (2026-12-22, frame turned -3.84 deg square to the enclosure):
                                            six battered steps (arrises chamfered), coursing ledges, casing patches, scree heaps + talus; Lauer's restored SE stretch as a `palace_facade`
                                            (bastions every 6.4 m, niches, false doors, the true gate's 1.05 m passage), the rest ruined courses; colonnade of
                                            40 reeded columns on tongue walls, clerestory, log ceiling, transverse hall; South Court (altar, B
                                            markers), South Tomb + panelled chapel wall under 65 cobras; Heb-Sed court (13 + 12 dummy chapels,
                                            dais), Temple T; Houses of the South/North with lotus/papyrus columns in their courts' recesses;
                                            mortuary temple, the north entrance trench to 3.4 m (`site.dig`), the serdab with eye holes + statue
    egypt.py      (a library)               Egyptian pieces: `palace_facade` (niched serekh panelling, false doors, a true gate) and `side_box`/
                                            `boxes` (axis-aligned boxes grouped into instanced parts), `reed_plan`, `papyrus_plan`, `umbel`, `bud`,
                                            `uraeus` (cobra loft), `curved_top` (a shrine front's segmental outline for a `screen`)
    karnak.py     karnak.json               Karnak's main axis: `pylon()` (battered towers, torus + cavetto `loft` cornice, leaning flagpole-niche
                                            lofts, gate; ruined heights), `column_kind()` (open/closed papyrus: base, swelling shaft, bands,
                                            capital loft, abacus), the Great Hypostyle Hall (134 columns, clerestory grilles, architraves, the
                                            roof's remains), Great Court (Taharqa's column), criosphinx avenue (lofts + kit.horn_loft), obelisks,
                                            Sacred Lake (ground cut round it by kit.tiles)
    tokyo_tower.py tokyo-tower.json         Tokyo Tower (2026-12-23 arch pass): OSM plan and widths (frame turned to the tower's faces, the
                                            south leg +x +z), the lattice as `bars` from lattice.py (patterns by height: x2 / xh / x / k),
                                            grouped by paint band (orange to the Main Deck, seven bands over it), arches and belt, FootTown
                                            (OSM outline, four storeys, stairwell), the outdoor stair (stairs.drifting_spiral up the south
                                            leg, the lattice kept clear of it: lattice.clear_of), three lifts to the Main Deck and one to the
                                            Top Deck (`elevator` markers; walled at the stops, caged between), both decks walked
    lattice.py    (a library)               LATTICE TOWERS (2026-12-23, tokyo_tower): `table(rows)` (a smooth half-width profile),
                                            `stations(y0, y1, step, fixed)` (panel heights landing on fixed cuts), `square(...)`,
                                            `lattice(secs, pattern, faces, struts, top, bottom)` -> {"chord", "strut", "brace"} lines
                                            for `bars` (patterns x, xh, x2, n, k, w, none; or a function of panel and height),
                                            `clear_of(lines, boxes, w)` (members off a stair's way), `band_of(bands, y)`
    christ_redeemer.py christ-the-redeemer.json  Christ the Redeemer: the figure in `loft`s (robe, surface folds placed on its superellipse, cord,
                                            arms with hanging sleeve drapes via `b2`, mantle, head, hair), the stepped pedestal, the platform on
                                            Corcovado's granite top (a `loft`)
    samarra.py    samarra.json              the Great Mosque of Samarra as it stands (2026-12-22 rework, OSM-checked): the 240 x 156 m brick
                                            enclosure as `wall` bays between 44 half-round towers (on every third pier line on the qibla side), the
                                            16 doors (6 E, 5 W, 3 N, 2 by the mihrab) and 28 windows (24 on the qibla side, one an aisle), the mihrab
                                            recess + projection + marble columns, the 464 pier traces, the ziyada bank (376 x 444); the MALWIYA:
                                            a 38 m panelled socle, `stairs.outer_spiral` (5 turns anticlockwise, 33 m across at the foot, turns
                                            11 -> 6 m high), its cone as `spiral_core` drums, the top storey, the 8-arched pavilion (`ring`) with a
                                            spiral stair to the top platform at 52 m -- all walked to (accesscheck CELL=.5)
    epidaurus.py  epidaurus.json            the Theatre of Epidaurus: 55 rows as arc `sweep`s (34 + 21, the diazoma), proedria, 13 + 23 stairways,
                                            the hill a `terrain` carved to the seats' heights, the analemmata as `screen`s on the radial lines,
                                            the round orchestra, the skene's foundations, the two parodos gateways
    krak.py                                 Krak des Chevaliers about 1271 (osm/krak-des-chevaliers.json, -dem.json): curtain.py's ward in two skins, vaulted ranges swept along their lines with open eyes, towers on any plan (2026-12-24)
    great_zimbabwe.py                       Great Zimbabwe in the 14th century (osm/great-zimbabwe.json, -dem.json): White's 1903 plan fitted to OSM's outline (`G`), Hall's hill plan (`H`); `stone` any dry wall with gates, `house` instanced daga houses, `boulder` drawn back from the ways; also writes its two patterns, finish and doors (2026-12-24)
    guggenheim_bilbao.py                    the Guggenheim Museum Bilbao (osm/guggenheim-bilbao.json): one `Loft` through guide curves makes every titanium petal, sail, canopy and Serra plate; `door()` cuts each wall it passes through and sets its marker (2026-12-25)
    elbphilharmonie.py                      the Elbphilharmonie (osm/elbphilharmonie.json; elbphilharmonie_kit.py): `Region` plans of convex cells with holes, `Terrace` a hall's rows, soffit, parapet and seats behind any line; five kinds of pane in five tints; `fit_roof` eight hollow sails through the surveyed peaks (2026-12-25)
    carcassonne.py carcassonne.json         the Cite of Carcassonne ON ITS OSM PLAN, built on curtain.py (2026-12-22): both rings on their true
                                            shield-shaped lines (the towers' bumps stripped off the survey's line), 45 surveyed towers at their
                                            own places and sizes -- D towers with slate (Gallo-Roman north front: tile) cones on the inner ring,
                                            open-gorge half drums and a few closed ones on the outer -- walks continuous through every tower,
                                            flights from the town and the lists, newel stairs; the Porte Narbonnaise (prowed twin towers and
                                            gate block), its barbican's half moon, the Porte d'Aude, the Chateau Comtal (curtain from the town
                                            wall round to it, its towers, gate, hoardings, moat, bridge, its barbican), the caponniere
                                            down the west slope to the Grande Barbacane's stump, the Tour Pinte, the square Treseau, Saint-Nazaire on its cross plan, 199 houses on their surveyed footprints (`sweep`
                                            `paths`), the town's platform over the lists, the hill (two `terrain`s)
    curtain.py    (a library)               THE CURTAIN: a fortification along any line -- closed or open, concave, on sloping ground -- written
                                            as the engine's own parts: the wall swept with its walk (walked) and breastwork, merlons as one shared
                                            box part; towers round / D / square / open-gorge, the walk through each by doors at its height, floors,
                                            newel stairs through wells, loops, cone / low / pyramid / deck tops, plinths; `gate` (a passage with the
                                            walk over it), `gatehouse` (a block between two towers), `flight` / `flights_auto` (stairs up the inner
                                            face), `hoard` (timber hoardings); a curtain may end in another's tower (`start`/`end`). docs/arch.md
    golden_temple.py golden-temple.json     the Golden Temple, Amritsar: the pool and parikrama, the causeway and its lamps, the sanctum (marble
                                            and pietra dura below, gilt above, corner chhatris as `component`s, ribbed onion dome, kalash), the
                                            Darshani Deori, the Akal Takht's five storeys, Nishan Sahibs, bungas, the clock-tower gate
    hatshepsut.py hatshepsut.json           Hatshepsut's temple at Deir el-Bahari: the cliff bay a `terrain`, three terraces with colonnaded
                                            porticoes, the ramps (sloped `prism`s) with lions, the Hathor and Anubis chapels, the 22 Osiride
                                            `statue`s with wrapping `loft`s, falcons, the upper court and sanctuary, Mentuhotep's ruin beside
    mausoleum.py  mausoleum-halicarnassus.json  the Mausoleum at Halicarnassus (Jeppesen's reconstruction, Waywell's sculpture; rev.
                                            2026-12-22): the 242 x 105 m terrace, its east propylon; the podium in three tiers over the
                                            38.5 x 32.5 m cutting, centauromachy and Amazonomachy friezes (greekgen.py `mausoleum-*`),
                                            battle groups, corner horsemen and the hunt on its ledges; 36 Ionic columns with dentils,
                                            portrait `statue`s between, the chariot frieze on the cella, coffered ceilings; the 24-step
                                            pyramid (one `crepidoma`), 36 lions at its foot; quadriga.py with Mausolus and Artemisia; the
                                            western stair (site.dig), passage and burial chamber with the sarcophagus
    hellenistic.py (a library)              HELLENISTIC MONUMENT PIECES (2026-12-22): `stepped_roof` (a stepped pyramid roof as one
                                            crepidoma), `frieze_band` (a frieze slab and fillets on each face of a block, for a finish's
                                            relief painting), `marble_figure` (statue-group figures in lofts, instanced: warrior, amazon,
                                            fallen, hunter, rider, draped, archer), `lion_standing`, `boar`
    colossus.py   colossus-of-rhodes.json   the Colossus of Rhodes (one reconstruction: beside the harbour mouth, not astride): the bronze
                                            Helios `statue` with torch on a stepped marble pedestal, crown rays by `spike_loft`, moles, walls,
                                            towers (`merlon_ring`), triremes and merchantmen
    pharos.py     pharos-of-alexandria.json  the Pharos of Alexandria after Thiersch (1909) and Ibn al-Shaykh (2026-12-22): the island's tip,
                                            reef rocks, breakwater (components/mole), landing steps, the enclosure (corner towers, gate),
                                            the ramp on arches to the door; the square stage a battered SHELL (`sweep` `sharp`, plumb
                                            inside) with the RAMP for pack animals wound 5.5 times round the core (one sharp `sweep`,
                                            level corner landings, 1:7.2) to the terrace; Tritons (hellenistic.marble_figure "triton"),
                                            the dedication's letters; the octagon (enclosure, windows) and the drum each with a spiral;
                                            the lantern (8 columns, hearth, fire, bronze mirror), cupola, Zeus Soter
    kailasa.py    kailasa.json              the Kailasa temple, Ellora (reworked 2026-12-22 on OSM's 84.6 x 45.6 m pit): the hill a `terrain`
                                            holed over the rock band round the court; the band as `kit.tiles` boxes round the cut chambers
                                            (galleries on three sides, the back one in two storeys, the Lankeshvara over the north gallery,
                                            the river goddesses' shrine, the rock-cut stairs) and above them the lava BEDS as U-shaped
                                            prisms with ragged faces stepping back; the gopura (passage, upper storey, hara, shala crown) in
                                            the screen; bridges, Nandi mandapa (Nandi), dhvajastambhas, court elephants; the plinth borne by
                                            half elephants and lions, flank stairs to the terrace; porch, 16-pillar mandapa (roof lotus and
                                            lions), antarala, sanctum with the linga, the vimana (dravida.vimana), five subshrines
    dravida.py    (a library)               DRAVIDIAN parts (2026-12-22, kailasa; for meenakshi, Shore Temple, Brihadishvara), all instanced by
                                            placements: `kudu` (horseshoe dormer + its hollow), `kuta` (square aedicule, kapota, square/
                                            octagonal/round domed roof, finial), `shala` (barrel-roofed aedicule, kudu gables, ridge pots),
                                            `hara` (kutas on the corners, shalas along the sides, the link wall), `pilasters` (round a block,
                                            skip a doorway), `pillar` (base, square shaft, band, cushion capital, abacus, bracket; `lite`: square cushion; `octagonal`: square-to-octagon shaft, cross bracket),
                                            `adhishthana` (moulded base), `vimana` (talas in haras, griva, octagonal/square/round shikhara
                                            with four gabled nasis, a cap about the griva's width, flat lotus, stupi; `hollow` haras with kudu hollows);
                                            beasts: `elephant` (in the round or `half` out of a frieze, the rock left between its legs), `lion`
                                            (seated vyala), `nandi` (recumbent bull)
    knossos.py    knossos.json              the Palace of Knossos: central and west courts, kouloures, the West Magazines and pithoi, the
                                            rooms in ruin as quantized wall `box`es, Evans's rebuildings (north bastion with the bull relief,
                                            the Throne Room's upper hall, the South Propylaeum, the east wing and Grand Staircase), Minoan
                                            columns tapering downward (`columns()`), horns of consecration (`horns()` from `horn_loft`)
    rushmore.py   mount-rushmore.json       Mount Rushmore: the mountain a `terrain` with the carved face and the talus, four heads by
                                            `head()` -- a mass `loft` with features laid on as `blob_loft`s (brow, eyes and pupils, cheeks,
                                            nose, lips, chin, ears, hair), Washington's collar, Jefferson leaned, Roosevelt's spectacles
                                            (closed `sweep`s) and moustache, Lincoln's beard -- boulders, ponderosa pines
    cliff_palace.py cliff-palace.json       Cliff Palace, Mesa Verde: the alcove a half dome cut in the cliff as stacked `prism` slabs, the
                                            overhang and mesa, the floor a `terrain` with the 23 kivas as holes (each a `ring` with pilasters),
                                            ~150 rooms as blocks of 1-4 storeys stepping up to the back, T doorways, vigas, the Square and
                                            Round Towers, ledge rooms, pinyon and juniper
    venetian.py   (a library)               Venetian Gothic parts: arcade() (columns, ogee/pointed arches; quatre={'ring': True} -> lace(): pierced
                                            tracery of rings and quatrefoils, open balustrade), merlons, rope corners, balcony-windows, covered_bridge (doges_palace.py)
    monument.py   (a library)               Site: one landmark's building, finish and index entry; box(), heightfield(), lines(), pattern shorthands
    antiquity.py, arches.py, greek_west.py, washington.py, passage_tombs.py, roman_works.py,
    ravenna.py, belem.py, cathedrals.py, dahshur.py, pula.py, lion_gate.py, towers.py,
    memorials.py, obelisks.py, greek_ruins.py, cathedrals_more.py,
    amphitheatres.py, roman_temples.py, ottoman_mosques.py, eastern_domes.py, towers_east.py, maya_nile.py, bridges_more.py, cathedrals_gothic.py, romanesque.py, romanesque_late.py, tuscan.py, early_mosques.py, paris_domes.py
                                            landmarks added from 2026-12-26 on, two to four a file (docs/arch.md); each runs all of its
                                            own, or the names given
    skyline.py    (also a library)          `High`: a tower is a plan that changes with the height; 10 skyscrapers; skyline_more.py 12 more (towers with pods, SOHOs, estates)
    towers_mapped.py                        towers and halls of Asia sliced from OpenStreetMap, with their gardens (Nanjing, The Hive, Interlace, Keppel Bay, Jewel, Daxing ...)
    modern_forms.py, freeform.py            concrete and glass from 1958 on: Brasilia's palaces, shells poured through sections (`skin`, `bubble`, `net`)
    setting.py                              what lies round a house: `mapped` lays OpenStreetMap's lawns, woods, water, ways (plan, outline, reach read it), pools and jets, beds, trees, lamps, porches with real doors; `T.looks` carries their colours
    masonry.py    (a library)               `Hall`: houses in storeys, domes of nine outlines, belfries, turrets, kiosks, arcades, roofs; used by domed_churches.py and temples_west.py (each a table),
                                            palaces_east.py, palaces_west.py, romantic_castles.py, quinta.py (Regaleira: a hill, its wells and tunnels), halls_1950.py, cairo.py (with mamluk.py)

To look at a building's statues in the lab, `arch_lab.html?statues=1` draws its `statue` markers (without them it leaves them out).

Run with `python3 code/tools/archgen/<name>.py`. Edit the script rather than the JSON when the change is to the
arithmetic; a JSON file's own `params` can still be changed directly for everything that is an expression.
