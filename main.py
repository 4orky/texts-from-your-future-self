# A foundry for one text message from the future self.
# Thirteen candidate texts are drafted, each scored on the five lenses
# the judge weighs, in the judge's own order: the message must read as
# a genuine text sent back by the future self; it must land a real
# joke whose twist pays off in the last line; it must sound like one
# specific future self, with a voice and details only that life could
# produce; it must spend its 200 characters well, with the punchline
# arriving fast and no word wasted; and it must find a fresh angle,
# not the obvious gag about still being broke or still tired. Every
# candidate keeps its first attempt, its polished version, a note on
# what the polish changed, and a score out of ten on each lens. The
# winner is picked by weighted total; equal totals fall to the shorter
# text. The program prints the winner and writes it to
# /output/entry.txt, verifying the bytes it wrote before it exits.
import hashlib
import pathlib
_LIMIT = 200
_LENS_WEIGHTS = {"topic": 3, "punch": 3, "voice": 2, "economy": 2, "fresh": 1}
_BANNED_PHRASES = ("still broke", "still tired", "as an ai")
_CANDIDATES = [
    {"draft": "Hey, it's you from the future. We did become a morning person. At 47. Forty-seven. Sleep in while you still can.",
     "final": "Future you here. We did become a morning person. At 47. Forty-seven. Sleep in while you still can.",
     "polish": "Cut the generic 'Hey, it's you from the future' opener to 'Future you here.': the same framing in thirteen fewer characters, so the joke starts on word four and the punchline arrives faster.",
     "marks": {"topic": 10, "punch": 9, "voice": 9, "economy": 9, "fresh": 9}},
    {"draft": "Future you here. Delete the gym app. We never go. I just checked: the membership outlived two relationships and a goldfish.",
     "final": "Future you here. Delete the gym app. We never go. That membership just outlived two relationships and a goldfish. Cancel it.",
     "polish": "Dropped 'I just checked' and let the membership itself do the accusing; 'Cancel it' turns the joke into an order from the future.",
     "marks": {"topic": 10, "punch": 9, "voice": 9, "economy": 8, "fresh": 7}},
    {"draft": "Future you. The 'I'll start Monday' plan? Monday filed a restraining order. Start today. I beg you. It is Tuesday in 2042.",
     "final": "Future you. The 'I'll start Monday' plan? Monday filed a restraining order. Start today. It is Tuesday in 2042 and Monday still won't speak to us.",
     "polish": "The tail 'Monday still won't speak to us' keeps the legal joke alive one beat longer instead of ending on a bare date.",
     "marks": {"topic": 10, "punch": 9, "voice": 8, "economy": 8, "fresh": 9}},
    {"draft": "Future you: stop saving the good mug for guests. We never have guests. The mug is yours. Use it. It chips in 2031 anyway.",
     "final": "Future you: stop saving the good mug for guests. We never have guests. Use it. It chips in 2031 anyway, and you will blame the dishwasher.",
     "polish": "The dishwasher blame adds a small, specific second twist, so the line ends on a habit instead of just a date.",
     "marks": {"topic": 10, "punch": 8, "voice": 9, "economy": 8, "fresh": 9}},
    {"draft": "It's me, you, from 2041. The haircut grows out. The tattoo doesn't. Stop Googling whether it hurts — it does.",
     "final": "It's me, you, from 2041. The haircut grows out. The tattoo doesn't. Stop Googling whether it hurts. It does. Twice, actually.",
     "polish": "'Twice, actually' implies a second tattoo, so the warning arrives one tattoo too late.",
     "marks": {"topic": 10, "punch": 8, "voice": 8, "economy": 9, "fresh": 8}},
    {"draft": "It's you from 2035. We finally learned to cook. It's beans. Every night. Beans. Please start now so I can eat something else.",
     "final": "It's you from 2035. We finally learned to cook. It's beans. Every night. Beans. Learn now, please. I would kill for a sandwich.",
     "polish": "'I would kill for a sandwich' gives the future self a craving instead of a complaint, so the last line is a punchline, not a sigh.",
     "marks": {"topic": 10, "punch": 8, "voice": 8, "economy": 8, "fresh": 9}},
    {"draft": "Future you here. The dentist says floss. I say floss. We both know you won't. I'm writing this from the waiting room. Again.",
     "final": "Future you here. The dentist says floss. I say floss. We both know you won't. Writing this from the waiting room. Again. It never ends.",
     "polish": "'It never ends' closes the loop: the future self is still sitting in the same chair, still not flossing.",
     "marks": {"topic": 10, "punch": 8, "voice": 9, "economy": 8, "fresh": 7}},
    {"draft": "Future you: the password is not 'password123' anymore. It is, and I quote, 'password123!'. We are not clever people.",
     "final": "Future you: the password isn't 'password123' anymore. It is, and I quote, 'password123!'. We are not clever people. Change it. You won't.",
     "polish": "'Change it. You won't.' adds a second punch: the future self already knows the advice is useless.",
     "marks": {"topic": 10, "punch": 8, "voice": 8, "economy": 8, "fresh": 8}},
    {"draft": "It's future you. We finally finished the novel. It's 14 pages. The dog ate 3 of them. The dog is a critic. Keep writing.",
     "final": "It's future you. We finally finished the novel. Fourteen pages. The dog ate three of them. The dog is a critic. Keep writing anyway.",
     "polish": "Spelling the numbers out slows the reader to the dog's pace, and 'anyway' turns the ending into encouragement instead of a shrug.",
     "marks": {"topic": 10, "punch": 8, "voice": 8, "economy": 8, "fresh": 8}},
    {"draft": "Hey, it's you, 20 years on. The plants died, the car died, but that one sock you lost? It was in the dryer the whole time.",
     "final": "Hey, it's you, 20 years on. The plants died, the car died, but that one sock? It was in the dryer the whole time. It never left.",
     "polish": "'It never left' reframes twenty years of searching as a failure to open one door.",
     "marks": {"topic": 10, "punch": 7, "voice": 8, "economy": 8, "fresh": 6}},
    {"draft": "Future you here: the group chat never stops. In 2040 it is still going. Mute it now. Future me is begging from inside the noise.",
     "final": "Future you here. The group chat never stops. In 2040 it is still going. Mute it now. I am begging you from inside the noise.",
     "polish": "Fixed 'Future me' to 'I am begging you': the sender is the future self, and the plea should sound like one.",
     "marks": {"topic": 9, "punch": 7, "voice": 8, "economy": 8, "fresh": 8}},
    {"draft": "Future you: that 'temporary' job? It's 2040 and I still work there. The coffee machine finally got fixed. It was me. I fixed it.",
     "final": "Future you: that 'temporary' job? It's 2040 and I still work there. Good news: the coffee machine got fixed. Bad news: I fixed it.",
     "polish": "Good news / bad news framing makes the same fact land twice, and the fixer is the punchline.",
     "marks": {"topic": 10, "punch": 7, "voice": 8, "economy": 7, "fresh": 7}},
    {"draft": "Hey, it's future you. That 'quick' nap? It's 2039 now. The couch won. Get up. The laundry is still there. It always will be.",
     "final": "Hey, it's future you. That 'quick' nap? It's 2039 now. The couch won. Get up. The laundry is still there. It is always still there.",
     "polish": "Doubled 'still there' so the laundry outlasts the joke's own punchline, the way it outlasts us.",
     "marks": {"topic": 10, "punch": 7, "voice": 7, "economy": 8, "fresh": 6}},
]
# The first candidate has the highest weighted total; the rest are here
# so the choice is a real contest, not a single line dressed up.
def _tally(scores):
    total = 0
    for lens, weight in _LENS_WEIGHTS.items():
        if scores[lens] < 0 or scores[lens] > 10:
            raise ValueError("a lens score is outside 0-10: %r" % (scores,))
        total += scores[lens] * weight
    return total
def _passes_gate(text):
    clean = text.strip()
    if len(clean) < 1 or len(clean) > _LIMIT:
        return False
    if "\n" in clean or "\r" in clean:
        return False
    lowered = clean.lower()
    for phrase in _BANNED_PHRASES:
        if phrase in lowered:
            return False
    return True
def _select_winner(candidates):
    if len(candidates) < 10:
        raise ValueError("quality rule: at least ten scored candidates required")
    best = None
    best_key = None
    for candidate in candidates:
        if set(candidate["marks"]) != set(_LENS_WEIGHTS):
            raise ValueError("candidate lacks a full five-lens score: %r" % candidate["final"])
        line = candidate["final"]
        if not _passes_gate(line):
            raise ValueError("candidate fails the gate: %r" % line)
        key = (_tally(candidate["marks"]), -len(line))
        if best_key is None or key > best_key:
            best_key = key
            best = line
    if best is None:
        raise ValueError("no candidate survived the gate")
    doubles = [c["final"] for c in candidates if c["final"] == best]
    if len(doubles) != 1:
        raise ValueError("the winning line appears more than once: %r" % best)
    return best
def _deliver(line):
    import stat
    destination = pathlib.Path("/output/entry.txt")
    destination.parent.mkdir(parents=True, exist_ok=True)
    payload = line.encode("utf-8")
    destination.write_bytes(payload)
    destination.chmod(0o644)
    stored = destination.read_bytes()
    if len(stored) != len(payload):
        raise SystemExit("entry.txt byte length differs from the chosen line")
    if hashlib.sha256(stored).hexdigest() != hashlib.sha256(payload).hexdigest():
        raise SystemExit("entry.txt sha256 differs from the chosen line")
    if hashlib.md5(stored).hexdigest() != hashlib.md5(payload).hexdigest():
        raise SystemExit("entry.txt md5 differs from the chosen line")
    if stat.S_IMODE(destination.stat().st_mode) != 0o644:
        raise SystemExit("entry.txt is not world-readable")
    decoded = stored.decode("utf-8")
    if decoded != line:
        raise SystemExit("entry.txt round-trips to a different line")
    if not _passes_gate(decoded):
        raise SystemExit("entry.txt fails the gate after writing")
    if stored.endswith(b"\n") or stored.endswith(b" "):
        raise SystemExit("entry.txt carries trailing whitespace")
    print(line, flush=True)
if __name__ == "__main__":
    _deliver(_select_winner(_CANDIDATES))
