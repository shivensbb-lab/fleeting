# 16: Guest stories

Who comes to Ridge Camp, what they ask for, what makes or breaks their stay, and the wildlife that walks through camp
at night. Doc 07 §4 has the rules (stays, requests, what guests can't do); doc 14 has the lodge. This doc is the
writers' and designers' material.

**Data:**
- Guest types and their scoring weights: `DT_GuestArchetypes.csv`.
- Requests: `DT_GuestRequests.csv`.
- Lodge incidents: `DT_LodgeIncidents.csv`.

`test_guest_stories.py` checks the tables against each other, the species and the behaviour sheets (doc 15), and that
every request, incident and guest type appears in this doc.

**Ground rules:**
- **All guests are fictional.** Names are examples for writers: no real people.
- **No guest ever pays you** (Shiv: salary only). Their stars feed your raise and your exams.
- **A stay is 3 nights, 6–7 drives.** Guests have their own day at the lodge (doc 14 §4) when they're not with you.

## 1. Guest types

Each type has a patience, a fear level, what they score highest and a wishlist (`DT_GuestArchetypes`). Below are the
people behind the numbers, with two example guests each for writers.

### First-time safari

They booked this trip for years. Everything is new, every animal is the best thing they've ever seen, and they want
the Big Five. Patience is short (45 minutes at a quiet sighting) and they love being told things.
- **Example guests:** a retired teacher couple from Leeds on a 40th-anniversary trip; two sisters from Seoul who
  saved up after university.
- **Delighted by:** a first lion, a guide who explains, an elephant family crossing in front of the car.
- **Upset by:** long empty stretches, another car blocking their view, "we might not see a leopard".
- **Their arc:** day 1 everything is magic; day 2 they start counting the Big Five; day 3 it's about one missing
  animal.

### Pro photographer

Here to work. Long lenses, beanbags, and strong opinions about light. The most patient guest (150 minutes) as long as
the animal might do something.
- **Example guests:** a wildlife photographer from Cape Town on a magazine commission; an amateur with professional kit
  from Munich, on their tenth safari.
- **Delighted by:** the sun behind them, low angles, a cheetah hunt, a leopard in a tree at golden hour.
- **Upset by:** the engine running (camera shake), parking with the light in their face, other guests talking through
  the shot, leaving before something happens.
- **Their arc:** quietly judges your positioning on day 1; if you get it right, they ask for you by name next time.

### Honeymooners

Comfort and romance first, animals second. They score the bush breakfast and the sundowner as highly as any sighting.
- **Example guests:** a couple from Mumbai on their first trip abroad together; newlyweds from São Paulo who eloped.
- **Delighted by:** a private sundowner on a hill, elephants at dusk, a quiet moment with no other cars.
- **Upset by:** being crammed into a car with a noisy family, a rushed breakfast, being woken at 05:30 every day.
- **Their arc:** easy to please until the honeymoon tent has an elephant outside it at night: thrilling or terrifying,
  depending on how you handle it (§4).

### Family with children

Two parents, two or three children aged 6–14. The shortest patience (30 minutes); they care about comfort and about
being told things (interpretation weight 1.4).
- **Example guests:** a family from Nairobi on a school-holiday trip; a family from Ohio with a bird-mad 12-year-old
  and a bored 8-year-old.
- **Delighted by:** baby elephants, warthogs running with their tails up, hippos yawning, tracking a dung trail on
  foot.
- **Upset by:** long waits, kills, bumpy tracks, a parent who decides you scared their child.
- **Their arc:** the children decide the review. Win them over and the parents follow.

### Birder

Has a life list and a notebook. Cares about birds twice as much as anything else (bird weight 2.0) and is happy at a
marsh edge for two hours.
- **Example guests:** a retired engineer from the Netherlands chasing their 1,000th species; a young ornithology
  student from Kampala on a research break.
- **Delighted by:** a secretarybird hunting, ground hornbills booming at dawn, a guide who knows the calls.
- **Upset by:** driving past a bird to chase a lion, other guests talking over a call, misidentification.
- **Their arc:** pairs badly with a first-timer in the same car (§3).

### Nervous guest

Came because their partner wanted to. High fear (0.6): close animals, open vehicles and night walks all worry them.
- **Example guests:** an accountant from Toronto who has never camped; a grandmother from Lyon travelling with her
  grandson.
- **Delighted by:** giraffe and zebra at a calm distance, being told why they're safe, a smooth road.
- **Upset by:** an elephant mock charge, lions close to the car, bumpy tracks, the askari walk in the dark.
- **Their arc:** the guest you can turn around: by day 3, with patience, they're the one asking to stay longer.

### Repeat / VIP

Has been to the Mara many times and has seen the Big Five. Wants the rare and the unusual, and judges the guiding more
than the sightings (behaviour weight 1.8).
- **Example guests:** a tech founder from Singapore on their sixth trip, travelling with a private photographer; a
  retired surgeon from Edinburgh who first came in 1985.
- **Delighted by:** wild dogs, a caracal, honey badgers, a guide who tells them something they didn't know.
- **Upset by:** being treated like a first-timer, crowded sightings in the reserve, sloppy park-rule behaviour.
- **Their arc:** their review counts double toward Lodge Reputation; they're the reason upgrades unlock.

## 2. What they ask for

Guests ask at dinner, the morning briefing, on a drive or at midday. Accepting is a promise: keeping it builds trust,
breaking it costs more than saying no honestly (doc 07 §4). The trust numbers are in `DT_GuestRequests`.

| They say | Who asks | When | What it takes |
|---|---|---|---|
| "Do you think we'll see a leopard?" | Most guests | Dinner, briefing | Known territories, early starts; be honest about the odds |
| "We'd love to tick off the Big Five." | First-timers, families | Dinner | Rhino is the hard one: a thicket day, and maybe not this stay |
| "Can we photograph a river crossing?" | Photographers, VIPs, first-timers | Dinner, briefing | A full reserve day with a packed lunch; the herd may not cross |
| "Can we stay with the cheetah until she hunts?" | Photographers | On a drive | Patience against the other guests' boredom |
| "Could we have breakfast out in the bush?" | Honeymooners, families, first-timers | Dinner | A safe, beautiful spot: sightlines, no buffalo in the thicket |
| "A sundowner on a hill, with a view?" | Honeymooners, VIPs, first-timers | Briefing, drive | Back on time: no driving in the reserve after dark |
| "Please, no more bumpy roads today." | Nervous guests, families | Drive, dinner | Comfort over coverage |
| "Can the kids track something?" | Families | Dinner, midday | A short walk to a safe track, close to the vehicle, with the askari |
| "Can we go out at night?" | VIPs, birders, photographers | Dinner | Conservancy only, red-filter spotlight; Guide grade |
| "Could we visit a Maasai village?" | First-timers, families, honeymooners | Dinner | Only through the community programme, done respectfully |
| "There are three birds I've never seen. Any chance?" | Birders | Dinner, briefing | Slow drives, wetland edges, long stops |
| "I don't want to see anything killed." | Nervous guests, families | Briefing | Read a hunt early and drive on: a promise you can't fully control |
| "We've come back for the wild dogs." | VIPs | Dinner | Radio goodwill: dogs move fast and far; Guide grade |
| "Serval or caracal: that's what I'm after this time." | VIPs, photographers | Dinner | Dawn and dusk on the marsh and escarpment edges; Guide grade |
| "Can we just sit by the river and watch the hippos?" | Honeymooners, nervous guests, families | Midday, drive | The viewing deck or a safe bank spot: an easy one to keep |
| "Can we leave before sunrise tomorrow?" | Photographers, birders, VIPs | Dinner | An earlier briefing and vehicle check for you |
| "I'd like to skip the afternoon drive and rest." | Nervous guests, honeymooners, families | Midday | Fewer in the car; tell the camp manager |

**Promises that fight each other** are the point: a photographer's "stay with the cheetah" and a family's "no kills"
in the same car is a choice, not a puzzle with a right answer.

## 3. Mixed vehicles

Up to six guests share your car. The best stories come from who sits together:

| In the car | The tension | Tools you have |
|---|---|---|
| Photographer + family | Long waits versus a bored 8-year-old | Seat the photographer on the sun side; give the kids a job (spotting, the bird book); split drives with Mama Njeri |
| Birder + first-timers | Stopping for a roller while they want lions | Promise a bird stop on the way back; teach the first-timers one bird call |
| Honeymooners + VIP | Romance versus "show me something rare" | A sundowner that's also on a known caracal route |
| Nervous guest + photographer | Close approach versus fear | Explain before you move in; keep the engine idling ready; never block an escape route |
| Family + family | Competing children | Turn it into a spotting game; the radio "code word" game (doc 07 §3) |

## 4. Nights at the lodge: incidents

Ridge Camp is unfenced, like real Mara camps. After dinner you and the askari walk guests to their tents (doc 14
§3), and that's where most incidents happen. Each one has a **right response** (keeps everyone safe and turns
fear into a story) and a **wrong one**. How guests feel depends on the incident's fear and thrill, their own fear
level (`BaseFear`), and how well you handled it:

- **Handled well:** low-fear guests get the thrill as satisfaction; nervous guests feel safe.
- **Handled badly:** fear wins for everyone, and dangerous animals can turn it into a real emergency.

| Incident | Where, when | Right response | Wrong response | Why |
|---|---|---|---|---|
| A hippo grazing on the path | Path, 19:00–23:00 | Stop and wait | Walk past | Never get between a hippo and the river; wait or go the long way round |
| An elephant feeding beside the honeymoon tent | Honeymoon tent, 20:00–23:00 | Wait at the main area | Walk past | Guests watch from a distance; the most talked-about night of the stay |
| A lone buffalo bull on the camp lawn | Path, 19:00–23:00 | Detour | Walk past | Old bulls are short-tempered; go round with the torch on it |
| Lions roaring close to camp | Anywhere, 20:00–23:00 | Stop and listen | Hurry | No danger at that distance: explain how far a roar carries |
| A hyena trotting past the boardwalk | Boardwalk, 20:00–23:00 | Keep together | Scatter | It's curious, not hunting you; torch on it, group together |
| Leopard eyes in the torchlight by the lugga | Boardwalk, 20:00–23:00 | Back to the main area | Walk past | Rare and unforgettable; walk back slowly, never turn and run |
| A crocodile on the bank below the viewing deck | Viewing deck, 19:00–23:00 | Keep off the steps | Walk past | The deck is safe; the river steps aren't |
| A honey badger raiding the kitchen bins | Kitchen, 20:00–23:00 | Let the askari handle it | Walk past | Fearless and bad-tempered; watch from the main area |
| Baboons on the dining-deck roof at breakfast | Main area, 06:00–09:00 | Guard the food | Feed them | Cover the food; never feed them (a park-rule breach) |
| Vervet monkeys raiding the bar | Main area, 11:00–15:00 | Shoo them away | Feed them | A midday side job (doc 14 §3) |
| Wild dogs running through camp at dawn | Anywhere, 05:00–07:00 | Stop and wait | Chase | Very rare; a story for every guest who saw it |
| Giraffe browsing by the tents at first light | Tents, 05:00–07:00 | Stop and wait | Approach | Gentle: let guests watch from their verandahs |

**Not yet in the game:** snakes on the path, scorpions, bushbabies and genets would make good incidents, but each
needs its own species row and model first (Shiv's one-model-per-species rule).

## 5. Story threads across a stay

Small arcs that writers can hang dialogue on (`DT_Dialogue`):

- **The missing animal:** a first-timer has seen four of the Big Five by day 3. Do you burn the last drive in the
  thicket for a rhino that may not show, or give everyone a great last drive elsewhere?
- **The photographer's shot:** a photographer asks to come back to the same leopard tree three times. On the third
  visit the light is perfect, if you positioned the car right the first two times.
- **The nervous guest's night:** the hippo on the path on night 1 scares them. Handled well, on night 3 they ask to
  stay up and listen to the lions.
- **The family's tracker:** the kids follow a dung trail with the askari at midday, and at dinner they explain it to
  the other guests. A five-star review from the parents.
- **The VIP who knew your mentor:** a repeat guest who first came with the head guide twenty years ago tests whether
  you're as good. Their review counts double toward Lodge Reputation.
- **The promise you couldn't keep:** you promised a crossing; the herd turned back. Honesty at dinner limits the
  damage; making excuses doesn't.

## 6. In Unreal

| Part | How |
|---|---|
| Guests | Characters with a profile from `DT_GuestArchetypes` and their own StateTree day at the lodge (doc 14 §7) |
| Requests | Rolled at dinner and briefing from `DT_GuestRequests` (who asks, when, minimum grade); kept or broken is tracked per guest and feeds their stars |
| Incidents | Rolled each night from `DT_LodgeIncidents` (place, hours, chance), spawning the real animal actor with its doc 15 reaction. The response is a choice in the moment (stop, detour, torch, back off) |
| Writing | Lines in `DT_Dialogue` (doc 08 format), one set per guest type for each request and incident |
| When | Slice 2 has one night incident (the hippo on the path); OW-2 has the full set (doc 14 §9) |
