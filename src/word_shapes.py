"""Build a speech vocabulary once from packaged outline artwork. No runtime lookups."""
from contextlib import closing
from functools import lru_cache
from pathlib import Path
import re
import sqlite3

# Only use complete icon names. A word taken from e.g. 'cloud-off' or 'brand-...'
# can have a very different meaning on its own.
_SKIP = set("""
can at old vs om notdef xxx bong explicit cannabis cigarette smoking beer martini wine
bomb skull coffin tombstone grave syringe pill pills needle razor sword swords axe blade
trident crosshair tank biohazard radiation radioactive virus prison password laser spy
poo bleach lighter roulette joker pentagram satan mickey pacman pokeball telegram facebook
twitter instagram linkedin figma github gitlab twitch youtube chromium chrome slack trello
codesandbox codepen framer dribbble microfrontends placeholder barcode transgender man woman
blind disabled deaf bible mosque church confucius menorah pray clubs club vscode meh
alpha beta alt baseline fall cast matchstick pick cross spirit siren tir zzz id hex
a an the and or if but so as of to in on up down for by from through with without
like just really actually basically still back will would must could should shall want
yes no okay ok well sure please thanks right very maybe all any more most other only first
""".split())

# Each line is an icon followed by spoken aliases. Inflect nouns and verbs
# separately so a noun such as "family" cannot produce a verb like "familying".
_OBJECTS = """
album ambulance anchor antenna apple armchair atom avocado award baby backpack badge balloon
banana banknote barrel baseball basketball bath battery beach bean bed bell bike bird birdhouse
boat book bookmark bottle bowl box bridge brush bubble bucket bug building burger bus butterfly
cable cake calculator calendar camera candle car carrot castle cat chair cherry circle clock
cloud coin computer cone cookie cow crown cube cup cupcake desk diamond disc dog dolphin door
dot dragon drone drum duck egg elephant engine eye fan feather file flag flower folder
football forest fork frog game ghost gift glass goat grape guitar hand hat heart helicopter
helmet horse house icon image jacket keyboard key kitten lamp laptop lemon letter lion list
machine map medal message monkey moon mountain mushroom note number orange owl package panda
park pen pencil phone photo piano picture pig pizza plane planet plant plate rabbit
rainbow rat river road rocket rose sandwich scooter screen shark ship shoe shop sign
snake snowflake song star stone story sun table tablet ticket tiger toy train tree triangle
truck turtle umbrella van video whale window worm camera robot asteroid comet satellite
screen book microphone speaker watch switch box brush cookie pizza ring tablet friend
"""
_NOUNS = """
lightbulb idea insight solution invention suggestion concept thought tip clue
brain mind decision choice reason opinion fact theory answer lesson
circle-question-mark question mystery doubt query
message-circle chat conversation discussion comment dialogue
message-square-text response phrase sentence explanation statement
speech story tale narrative joke speaker
book-open novel chapter reader author textbook
book-text page paragraph essay draft manuscript
book-a dictionary definition meaning
library collection resource reference source
school class student teacher classroom course
graduation-cap degree skill qualification achievement
puzzle problem challenge riddle puzzle example
sparkles surprise trick miracle secret discovery
wand spell wizard magician fairy
star favourite favorite hero wish highlight talent
trophy winner champion victory success prize reward
flag start beginning finish ending result outcome
target aim purpose objective intention destination
milestone step stage checkpoint milestone
hand-heart kindness favour favor hug friend
heart feeling emotion crush valentine
smile face grin delight
laugh giggle chuckle
frown worry fear concern disappointment
users family parent sibling relative neighbour neighbor guest customer client visitor member
person human individual adult kid boy girl mum mom dad brother sister
baby toddler infant newborn
hand finger thumb palm
eye sight vision glance
ear sound noise listener
mic recording singer song interview
music tune melody beat rhythm musician instrument concert band
headphones track album headphone
phone call conversation caller
mail email letter envelope invitation sender recipient
inbox notification delivery
bell reminder alert alarm
calendar event appointment schedule meeting date birthday holiday weekend month year week day
clock hour minute second moment instant delay
hourglass deadline interval period duration
sunrise morning dawn
sunset evening dusk
moon night midnight dream bedtime
cloud sky
cloud-sun forecast afternoon
cloud-rain shower raindrop puddle
cloud-lightning thunderstorm
snowflake flake snowball
umbrella shelter
flame fire spark candle
wind breeze gust
droplet drop liquid drink
waves ocean sea lake river stream waterfall tide wave
sailboat boat yacht voyage
ship ferry cruise sailor
beach island
tree branch forest woodland jungle orchard
leaf garden seed root vegetable
flower petal blossom bouquet bloom
mountain hill peak rock cliff valley landscape
earth continent country land nation
map region area district state territory
map-pin place spot address point location
building city town village apartment office
house room home bedroom kitchen bathroom roof
road street path highway lane
route journey trip adventure tour direction
compass guide explorer adventure
footprints shoe footprint
plane flight airport airline aeroplane airplane pilot
car ride vehicle taxi driver
train railway station
bike bicycle cycle cyclist
rocket spaceship astronaut mission launch
orbit satellite asteroid
planet orb
star constellation
telescope observatory scientist
atom particle molecule experiment
paw-print animal pet puppy kitten paw
fish shark dolphin whale
bird duck chicken eagle penguin
bug insect beetle bee
apple fruit snack
citrus orange
utensils meal lunch dinner breakfast restaurant dish recipe
coffee cafe tea
cake party celebration
store shop market business company
shopping-cart order purchase product
wallet budget payment cost price account
coins dollar cent saving expense fee
briefcase job career profession role worker
workflow project process routine method procedure system
list-todo task todo chore action item errand
list row entry option detail
file-text document record transcript excerpt contract
file-spreadsheet spreadsheet workbook dataset
notebook journal diary memo
folder directory category
clipboard form request survey
newspaper headline article update publication
chart-line chart trend statistic metric
chart-pie portion share fraction
chart-bar comparison figure
presentation slide deck demonstration demo
image picture drawing illustration painting visual scene portrait photograph photo
palette colour color shade artist
shapes symbol icon emoji object pattern design style animation
film frame clip movie
video animation
play game player
gamepad controller
monitor screen display desktop device
browser tab site website webpage browser
globe domain network link
smartphone mobile cellphone
keyboard button shortcut keystroke
mouse-pointer cursor
apps app application program feature widget
code function developer programmer script
bot assistant agent model chatbot
database archive backup
settings preference setting control adjustment
shield protection safeguard
lock permission codeword
wrench fix repair change improvement
triangle-exclamation-point warning issue error mistake risk failure exception
zap flash signal
battery charge
scale difference balance
ruler measurement length height width size distance
calculator calculation equation sum value amount
plus addition benefit advantage
minus reduction disadvantage
arrow-right arrow transition
"""
_VERBS = """
lightbulb suggest invent inspire realise realize solve discover
brain think know learn understand believe consider imagine wonder decide choose recognise recognize mean
memory remember recall forget remind
circle-question-mark ask question guess
speech speak talk say tell explain describe discuss mention announce pronounce teach
message-circle chat reply respond answer comment
ear listen hear
eye see watch look notice observe view peek
presentation show present demonstrate introduce display
book-open read study research
pencil write draw sketch edit design type
palette paint colour color
sparkles create make generate produce improve amaze surprise shine glow sparkle
wand transform become change turn morph
smile smile enjoy cheer welcome
laugh laugh giggle tickle joke
heart love care feel appreciate adore prefer
frown worry miss regret
hand-heart thank support encourage
hand-helping help assist offer give
handshake meet agree join invite
users share collaborate connect
hand wave hold touch reach
hand-grab grab take catch collect carry
gift receive deliver bring provide
search find search seek explore investigate inspect examine review
binoculars spot discover
compass guide navigate lead follow
map-pin locate visit arrive stay
footprints walk travel step jump climb dance
run run race
bike ride cycle
car drive
plane fly land
rocket launch lift
waves swim float flow
wind blow breathe
cloud-rain rain
cloud-snow snow
flame burn heat
sprout grow develop
utensils eat cook taste prepare
coffee drink
bed sleep rest wake relax dream
music sing dance play
play start begin resume continue
circle-stop stop finish end quit
clock wait last spend
calendar plan schedule organise organize book
bell alert notify
phone call ring
mail email message
send send post submit publish
download download install fetch
upload upload load
briefcase work manage handle
list-todo complete accomplish achieve
clipboard check test confirm verify approve
circle-check succeed pass accept allow
circle-x fail reject refuse cancel
circle-plus add include increase
circle-minus remove reduce subtract decrease
trash delete clear erase
copy copy duplicate
save save store keep
folder-open open enter access
door-closed close exit leave
shield protect prevent
lock lock secure
lock-open unlock
hammer build construct
wrench fix repair replace adjust
code code program implement
refresh-cw refresh update repeat retry reset
rotate-cw rotate spin
move move shift drag slide pull push reposition
expand expand enlarge stretch
shrink shrink minimise minimize
zoom-in zoom magnify
highlighter highlight mark
mouse-pointer click tap select point press
scroll scroll
arrow-right go proceed advance skip
arrow-left return undo reverse
arrow-up rise raise
arrow-down drop fall lower
shuffle mix switch swap exchange
split split separate divide
merge merge combine match fit
scale compare weigh
calculator count calculate measure estimate
wallet pay cost afford
shopping-cart buy order purchase sell
trophy win earn celebrate
target aim focus try attempt practise practice
"""
# Adjectives, adverbs, irregular forms, seasons and non-count nouns.
_EXTRAS = """
sparkles magic magical amazing awesome wonderful fantastic incredible exciting excited brilliant special creative beautiful beautifully lovely shiny unique fresh new newer newest
lightbulb clever smart smarter smartest intelligent curious interesting important useful helpful possible probably inspiration knowledge understanding
sun light bright brighter brightest sunny warm warmer warmest warmth hot hotter hottest daylight summer yellow gold golden
moon dark darker darkest late later tonight sleepy tired quiet quietly peaceful calm softly
sunrise early earlier earliest tomorrow
history past yesterday previous previously recent recently earlier original originally old older oldest ancient
calendar today daily weekly monthly yearly annual monday tuesday wednesday thursday friday saturday sunday january february march april june july august september october november december
clock time timing soon quick quickly short shorter shortest
hourglass long longer longest slow slowly patient patience waiting
wind air windy lighter lightest gently gentle
cloud cloudy grey gray soft fluffy
cloud-sun weather
cloud-rain rainy wet water
cloud-lightning lightning thunder electric electricity
snowflake cold colder coldest cool cooler coolest frozen ice icy winter white
flame heat fiery orange
droplet water liquid blue
leaf green nature natural environment autumn
flower spring pink purple pretty
tree wood wooden
earth global worldwide international australia australian world
mountain high higher highest tall taller tallest difficult hard harder hardest
arrow-down low lower lowest
arrow-left left backwards backward
arrow-right forward next ahead future
circle round circular whole complete
square square
triangle triangular
maximize big bigger biggest large larger largest huge giant enormous wide wider widest full
minimize small smaller smallest tiny little narrow narrower narrowest
scale equal similar different differently same equally heavy heavier heaviest
gauge speed fast faster fastest quick quickly rapid rapidly
zap energy energetic powerful instantly sudden suddenly
smile happy happier happiest happily happiness glad positive friendly fun nice wonderful great good better best joy joyful
laugh funny funnier funniest hilarious silly playful humour humor
frown sad sadly unhappy bad worse worst disappointed scared afraid sorry worried
angry angry mad upset frustrated
heart red favourite favorite loved loving kindly kind proud grateful
hand-heart together kindness
friends friendship friends
person child
footprints foot feet
leaf leaves
users people children families parents everyone
brain thought knew known understood chose chosen meant learnt
speech said told spoke spoken taught
ear heard audio loud louder loudest
eye saw seen visible clearly
eye-off hidden invisible
pencil wrote written drew drawn
sparkles made became shone
heart felt
hand-helping gave given
hand held
hand-grab took taken caught
gift brought
search found
compass led
run ran
bike rode ridden
car drove driven
plane flew flown
waves swam swum
wind blew blown
sprout grew grown
utensils ate eaten food delicious tasty hungry
coffee drank drunk thirsty
bed slept woke woken asleep awake
music sang sung musical
play began begun
clock spent
phone rang rung
send sent
save kept
arrow-left leftward
hammer built
arrow-right went gone going
arrow-up rose risen
arrow-down fell fallen
wallet paid money financial expensive cheap free
shopping-cart bought sold
trophy won successful successfully
circle-check done ready finished correct true working successfully exactly
circle-x wrong false failed missing
shield safe safely safety secure security
lock private privacy confidential
lock-open public available accessible
wifi online connected internet wireless
wifi-off offline disconnected
globe web digital
bot artificial intelligence ai computerised
code software programming technology technical
database data information storage
chart-line analysis analytics performance
newspaper news current latest
book-open fiction reading history
palette art colourful colorful
film animated cinematic
camera photography
arrow-down deep deeper deepest
search sought
handshake met
memory forgot forgotten
undo undid undone
arrow-left left
shield safe safety
cloud-rain rainy
school education learning
atom science scientific
calculator mathematics maths math
gamepad gaming
puzzle complex complicated confusing tricky
feather easy easier easiest simple simpler simplest simply easily
infinity forever always endless infinite
"""


def _plural(word):
    if re.search(r"[^aeiou]y$", word):
        return word[:-1] + "ies"
    return word + ("es" if word.endswith(("s", "x", "z", "ch", "sh")) or word in ("go", "hero", "do", "undo") else "s")


_DOUBLE = set("chat plan stop drop grab spot step spin swim run tap drag fit skip program".split())
_IRREGULAR = set("""think know understand choose mean speak say tell teach hear see read write draw
make become shine feel give hold take catch bring find seek lead run ride drive fly swim blow
grow eat drink sleep wake sing begin spend ring send keep leave build go rise fall split
cost pay buy sell win meet forget undo quit""".split())


@lru_cache(maxsize=1)
def build():
    """Return a shared, read-only-by-convention dict of lowercase word -> '@id'."""
    path = Path(__file__).resolve().parent / "assets" / "icons.sqlite"
    if not path.is_file():
        return {}
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro&immutable=1", uri=True)) as db:
        # Use indexed family terms and skip decompressing the artwork.
        icons = {}
        for family in ("lucide", "tabler"):
            for ident, name in db.execute("SELECT rowid, name FROM names WHERE names MATCH ?", ("family:"+family,)):
                icons.setdefault(name.replace(" ", "-"), "@" + str(ident))
    result = {name: token for name, token in icons.items()
              if len(name) >= 3 and name.isalpha() and name not in _SKIP}
    for noun in _OBJECTS.split():
        if noun in result:
            result.setdefault(_plural(noun), result[noun])
    for group in (_NOUNS, _VERBS, _EXTRAS):
        for line in group.strip().splitlines():
            name, *words = line.split()
            token = icons.get(name)
            if not token:
                continue
            for word in words:
                result[word] = token
                if group is _EXTRAS:
                    continue
                result[_plural(word)] = token
                if group is _VERBS:
                    stem = word + word[-1] if word in _DOUBLE else word
                    result[(stem[:-1] if stem.endswith("e") and not stem.endswith("ee") else stem) + "ing"] = token
                    if word not in _IRREGULAR:
                        past = stem[:-1] + "ied" if re.search(r"[^aeiou]y$", stem) else stem + ("d" if stem.endswith("e") else "ed")
                        result[past] = token
    for word in _SKIP:
        result.pop(word, None)
    return result
